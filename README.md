# RGB Live samples

Three things you can deploy to RGB Live's Inference Cloud, each in a folder of its own. Clone once, pick a folder, run one command.

| Folder | What it is | Deploy it with |
|---|---|---|
| [`onnx/`](onnx/) | A detector as an ONNX file with a short YAML definition. No code. | `rgb models deploy room-onnx.yaml` |
| [`model/`](model/) | A detector as a `model.py` with its weights: any model you can run in Python. | `rgb models deploy model.py` |
| [`pipeline/`](pipeline/) | A custom inference pipeline: find vehicles, then read their number plates. | `rgb tasks deploy plates.py` |

## Set up, once

Python 3.10 or newer, and an RGB Live account.

```sh
python -m pip install --only-binary=:all: --find-links https://pkg.rgb.live/ "rgb-live>=0.1.8"
rgb login
```

Deploying needs a key with the `deploy` permission. Never put a key in the code.

## Deploy one

```sh
git clone https://github.com/rgb-live/samples
cd samples/onnx
rgb models deploy --check room-onnx.yaml    # the dry run: nothing is sent
rgb models deploy room-onnx.yaml
```

The other two work the same way:

```sh
cd samples/model    && rgb models deploy model.py
cd samples/pipeline && rgb tasks deploy plates.py
```

What you deploy runs on a machine held for your organization alone, and is billed by the time it runs: see [pricing](https://docs.rgb.live/help/pricing/).

## Use what you deployed

By its name, like any built-in model or task:

```python
import rgb

session = rgb.Session("my-session")

# On every frame of a live stream
session.watch("camera", task="detect", model="room-onnx", name="room-onnx-out",
              params={"vocabulary": "room-onnx", "classes": ["person", "car"]})
session.subscribe("room-onnx-out", on_message=print)

# Over a stored video: one JSON line per frame
job = rgb.batch("rgb://video.mp4", task="detect", model="room-onnx",
                params={"vocabulary": "room-onnx", "classes": ["person", "car"]},
                out="rgb://room-onnx.jsonl")
job.wait()
```

For the pipeline, name the task and give no model: `task="plates"`.

## The samples

- **`onnx/`** `room-detector.onnx` is D-FINE nano trained on COCO, exported to ONNX at 640 x 640. `room-onnx.yaml` says what the file cannot: its class names, colour order, resizing and scaling. `tests/` holds one image and the cars the model finds in it; the platform runs it when the model first loads. For an ONNX file of your own, run `rgb models deploy your-model.onnx`: a guided command asks the same questions and writes the definition for you. Guide: [Deploy an ONNX file](https://docs.rgb.live/models/deploy-onnx/).
- **`model/`** The same network as a `model.py`: a class that loads the weights, moves them to the GPU, and turns a frame into a result, with its own preprocessing and postprocessing. Guide: [Deploy a model.py](https://docs.rgb.live/models/deploy-python/).
- **`pipeline/`** `plates.py` runs `detect` for cars, trucks and buses, stops when there are none, and otherwise runs `read` inside each vehicle's box. Guide: [Run a custom inference pipeline](https://docs.rgb.live/guides/custom-pipeline/).

## Sources and licence

The code in this repository is licensed under [Apache-2.0](LICENSE).

- The weights in `onnx/` and `model/` are D-FINE nano, from Hugging Face [`ustc-community/dfine-nano-coco`](https://huggingface.co/ustc-community/dfine-nano-coco) (Apache-2.0). The ONNX file is an export of those weights.
- The test image `traffic-10s.jpg` is a frame of "Rush hour" by Taurus Media Technik, from the [Xiph.org test media collection](https://media.xiph.org/video/derf/), whose notes for the sequence say: "Restrictions of use: No restrictions".
