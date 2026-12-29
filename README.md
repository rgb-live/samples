# RGB Live samples

## Start here: one question about one picture

[`quickstart/`](quickstart/) asks a vision-language model a yes-or-no question about `frame.jpg`, a street full of traffic. Nothing to deploy.

```sh
git clone https://github.com/rgb-live/samples
cd samples/quickstart
python query.py
```

It needs the `rgb-live` package and `rgb login`, once: see [the quickstart](https://docs.rgb.live/get-started/quickstart/).

## A question about your own live video

[`livestream/`](livestream/) asks a vision-language model what it sees on a live stream. Publish your webcam first, from [the example's page](https://docs.rgb.live/examples/query-a-livestream/).

```sh
cd samples/livestream
python ask.py
```

## A rule checked on a live stream

[`events/`](events/) publishes a sample video as a live stream and says when a person raises both hands, and when they lower them. Nothing to deploy.

```sh
cd samples/events
python watch.py
```

## A model over a stored video

[`archive/`](archive/) tracks every car in a video at a web address and saves their boxes, one line per frame. Nothing to deploy.

```sh
cd samples/archive
python track.py
```

## Deploy your own

Three things you can deploy to RGB Live's Inference Cloud, each in a folder of its own. Clone once, pick a folder, run one command.

| Folder | What it is | Deploy it with |
|---|---|---|
| [`onnx/`](onnx/) | A detector as an ONNX file with a short YAML definition. No code. | `rgb models deploy room-onnx.yaml` |
| [`model/`](model/) | A detector as a `model.py` with its weights: any model you can run in Python. | `rgb models deploy model.py` |
| [`pipeline/`](pipeline/) | A custom inference pipeline: find vehicles, then read their number plates. | `rgb tasks deploy plates.py` |

## Set up, once

Python 3.10 or newer, and an RGB Live account.

```sh
python -m pip install --only-binary=:all: --find-links https://pkg.rgb.live/ "rgb-live>=0.2.5"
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

Each folder has two programs that run what you deployed, by its name, on a sample video. Run them as they are:

```sh
cd samples/onnx
python live.py     # on a live stream: publishes the video on a loop and prints each result, for 20 seconds
python batch.py    # over a stored video, here one at a web address: runs one job, saves the results beside you
python request.py  # on one picture, as a single HTTP request: prints the result
```

`live.py` and `batch.py` in `model/` and `pipeline/` do the same for the model and the pipeline, and `request.py` in `model/` for the model. Each is about a dozen lines: read it to see how a deployed model is used by name.

## The samples

- **`onnx/`** `room-detector.onnx` is D-FINE nano trained on COCO, exported to ONNX at 640 x 640. `room-onnx.yaml` says what the file cannot: its class names, colour order, resizing and scaling. `tests/` holds one image and the cars the model finds in it; the platform runs it when the model first loads. For an ONNX file of your own, run `rgb models deploy your-model.onnx`: a guided command asks the same questions and writes the definition for you. Guide: [Deploy an ONNX file](https://docs.rgb.live/models/deploy-onnx/).
- **`model/`** The same network as a `model.py`: a class that loads the weights, moves them to the GPU, and turns a frame into a result, with its own preprocessing and postprocessing. Guide: [Deploy a model.py](https://docs.rgb.live/models/deploy-python/).
- **`pipeline/`** `plates.py` runs `detect` for cars, trucks and buses with tracking, runs `read` inside each vehicle's box, and remembers the fullest plate read for each vehicle from frame to frame. With no vehicle in view, `read` is not run. Guide: [Run a custom inference pipeline](https://docs.rgb.live/guides/custom-pipeline/).

## Sources and licence

The code in this repository is licensed under [Apache-2.0](LICENSE).

- The weights in `onnx/` and `model/` are D-FINE nano, from Hugging Face [`ustc-community/dfine-nano-coco`](https://huggingface.co/ustc-community/dfine-nano-coco) (Apache-2.0). The ONNX file is an export of those weights.
- The videos in `videos/` and the test image `traffic-10s.jpg` are from "Rush hour" by Taurus Media Technik, from the [Xiph.org test media collection](https://media.xiph.org/video/derf/), whose notes for the sequence say: "Restrictions of use: No restrictions".
