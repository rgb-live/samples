"""room-dfine: a detector of your own, as a model.py with its weights.

The network is D-FINE nano (Hugging Face ustc-community/dfine-nano-coco, revision
066438d3d8f0da137a37b38fdf3368fd4afceced, Apache-2.0), wrapped the way you would wrap your own model: your own
preprocessing and postprocessing around your own weights. The class names are COCO's 80, in the order the
network outputs them.

Deploy it from this folder:  rgb models deploy model.py
"""
import rgb

NAMES = [
    "person", "bicycle", "car", "motorcycle", "airplane", "bus", "train", "truck",
    "boat", "traffic light", "fire hydrant", "stop sign", "parking meter", "bench", "bird", "cat",
    "dog", "horse", "sheep", "cow", "elephant", "bear", "zebra", "giraffe",
    "backpack", "umbrella", "handbag", "tie", "suitcase", "frisbee", "skis", "snowboard",
    "sports ball", "kite", "baseball bat", "baseball glove", "skateboard", "surfboard", "tennis racket", "bottle",
    "wine glass", "cup", "fork", "knife", "spoon", "bowl", "banana", "apple",
    "sandwich", "orange", "broccoli", "carrot", "hot dog", "pizza", "donut", "cake",
    "chair", "couch", "potted plant", "bed", "dining table", "toilet", "tv", "laptop",
    "mouse", "remote", "keyboard", "cell phone", "microwave", "oven", "toaster", "sink",
    "refrigerator", "book", "clock", "vase", "scissors", "teddy bear", "hair drier", "toothbrush",
]


@rgb.model(
    name="room-dfine",
    task="detect",
    vocabulary=NAMES,
    runtime="2026.11",
    weights="weights/",
    input_size=(640, 640),
    tests="tests/cases.json",
)
class RoomDFine:
    def load(self, model_dir):
        # Heavy imports here, not at the top, so the file imports on a machine without them (rgb models deploy).
        from transformers import DFineForObjectDetection

        # No GPU here: build the model and read the weights from the folder beside this file.
        self.model = DFineForObjectDetection.from_pretrained(f"{model_dir}/weights").eval()

    def start(self, device):
        import torch

        # Move to the GPU and warm up.
        self.device = device
        self.model.to(device)
        with torch.inference_mode():
            self.model(pixel_values=torch.zeros(1, 3, 640, 640, device=device))

    def predict(self, frame, params):
        import torch
        import torch.nn.functional as F

        with torch.inference_mode():
            # Preprocess: uint8 [H, W, 3] RGB -> float32 [1, 3, 640, 640], stretched, pixel / 255.
            x = frame.tensor(self.device).permute(2, 0, 1)[None].float()
            x = F.interpolate(x, size=(640, 640), mode="bilinear", align_corners=False, antialias=True) / 255.0
            out = self.model(pixel_values=x)
            # Postprocess: score every (query, class) pair, keep the best, centre format to corners.
            prob = out.logits[0].sigmoid()
            wanted = params.get("classes")
            if wanted is not None:
                keep = torch.tensor([n in wanted for n in NAMES], device=prob.device)
                prob = prob * keep
            scores, flat = prob.flatten().topk(min(params.get("max_objects", 100), prob.numel()))
            cx, cy, w, h = out.pred_boxes[0].unbind(-1)
            boxes = torch.stack([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], -1).clamp(0, 1)
            threshold = params.get("threshold", 0.5)
            objects = []
            for score, i in zip(scores.tolist(), flat.tolist()):
                if score < threshold:
                    break
                objects.append({"label": NAMES[i % prob.shape[1]], "score": score, "box": boxes[i // prob.shape[1]].tolist()})
        return {"objects": objects}     # the task's own fields; the platform adds the rest of the result
