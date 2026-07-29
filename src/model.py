from stardist.models import StarDist2D
from pathlib import Path
from PIL import Image
import numpy as np
from csbdeep.utils import normalize
import os
import sys
from importlib import import_module
import pandas as pd
from tqdm import tqdm
from image_processing import highlight_boundary

# When bundled as a PyInstaller executable, stdout/stderr may be None.
# Redirect them to os.devnull so tqdm and other print-based code do not fail.
if getattr(sys, 'frozen', False):
    if sys.stdout is None:
        sys.stdout = open(os.devnull, 'w')
    if sys.stderr is None:
        sys.stderr = open(os.devnull, 'w')

try:
    from cellpose import models as cellpose_models
except ImportError:
    cellpose_models = None


def count_by_class(class_arr):
    class_dict = {}
    for class_id in class_arr:
        class_dict[class_id-1] = class_dict.get(class_id-1, 0) + 1
    return class_dict

class ModelAPI:
    def __init__(self, 
                 model_dir: os.PathLike,
                 img: Image.Image,
                 classes: int=1, # Useless parameter
                 annotate: bool=True):
        """StarDist2D Prediction wrapper, provides methods to return object count and create an annotated PIL image from model outputs

        Args:
            model_dir (os.PathLike): The directory containing the .config file for the stardist model 
            img (PIL.Image.Image): The image the prediction is being run on
            classes (int): The number of predicted classes the stardist model is set to run on, defaults to 1.
        """        
        
        model_dir = Path(model_dir)
        
        # If we're running as a bundled app, check for environment variable path
        if getattr(import_module('sys'), 'frozen', False) and os.environ.get('DEVISION_MODELS'):
            # If the model_dir is a relative path starting with 'models', use the environment variable
            if str(model_dir).startswith('models'):
                # Extract the subdirectory path after 'models/'
                subdir = str(model_dir).split('models/', 1)[1] if 'models/' in str(model_dir) else ''
                model_dir = Path(os.environ.get('DEVISION_MODELS')) / subdir
                print(f"Using bundled model path: {model_dir}")
        
        basedir = model_dir.parent
        name = model_dir.stem
        
        try:
            self._model = StarDist2D(
                config=None,
                basedir=basedir,
                name=name
            )
        except Exception as e:
            print(f"Error loading model from {model_dir}: {str(e)}")
            # Print directory content to help with debugging
            print(f"Directory exists: {os.path.exists(basedir)}")
            if os.path.exists(basedir):
                print(f"Files in {basedir}: {os.listdir(basedir)}")
            raise
        
        # Resize the image if the resolution is incorrect
        if img.size != (3024, 4032):
            img = img.resize((3024, 4032))
            
        self.annotate = annotate
        
        self._image = img
        self._nclasses = self._model.config.n_classes if self._model.config.n_classes != None else 1
        
        if self._model.config.n_channel_in == 3:
            img = img.convert('RGB')
        elif self._model.config.n_channel_in == 1:
            img = img.convert('L') 
        
        img_arr = np.array(img)
        # Ensure the array is always 3D (H, W, C)
        if img_arr.ndim == 2:
            img_arr = np.expand_dims(img_arr, axis=-1)
        self._arr = normalize(img_arr, 1, 99.8, axis=(0, 1))
        self._prediction_flag = False
        
        self._count = None
        self._out_image = None
        
    def _predict(self):
        n_tiles = self._model._guess_n_tiles(self._arr)
        lbls, details = self._model.predict_instances(self._arr, n_tiles=n_tiles, axes='YXC')
        
        if self._nclasses > 1:
            class_dct = {k+1:v for k, v in enumerate(details['class_id'])}
        else:
            class_dct = {k+1:1 for k in range(len(details['points']))}
            
        mask_image = Image.new(mode='L', color=0, size=self._image.size)
        mask_image.putdata(lbls.flatten())
        
        self._count = len(details['points'])
        
        if 'class_id' in details:
            self.count_dct = count_by_class(details['class_id'])
        else:
            self.count_dct = {}
            
        self.color_dct = {
            1: 'red',
            2: 'blue',
            3: 'green',
            4: 'yellow'
        }
        
        if self.annotate:
            self._out_image = highlight_boundary(self._image, mask_image, width=4, classes=self._nclasses, class_dct=class_dct, colors=self.color_dct)
        else:
            self._out_image = None
    def df(self):
        
        
        data_lst = [str(self._image_path.name), 
                    self._count] + [self.count_dct.get(i, 0) for i in range(4)]
        
        df = pd.DataFrame([data_lst], 
                     columns=['File', 
                              'Total Count', 
                              'Nonviable Count (Red)', 
                              'Two-Split Count (Blue)', 
                              'Four-Split Count (Green)', 
                              'Eight-Split Count (Yellow)']
                     )
        return df
    
    def get(self):
        if self._count is None or self._out_image is None:
            self._predict()
        return self._count, self._out_image


class CellposeAPI:
    _model_cache = {}  # class-level cache for loaded Cellpose models

    def __init__(
        self,
        model_path,
        img,
        annotate=True,
        gpu=False,
        diameter=None,
        flow_threshold=0.4,
        cellprob_threshold=-0.5,
        min_size=5,
        channel_axis=None,
        progress_callback=None,
    ):
        if cellpose_models is None:
            raise ImportError(
                "Cellpose is not installed. Install it with 'pip install cellpose'."
            )

        self.model_path = str(model_path)
        self.img = img
        self.annotate = annotate
        self.progress_callback = progress_callback
        try:
            import torch
            print(f"[DEBUG] torch.cuda.is_available = {torch.cuda.is_available()}")
            print(f"[DEBUG] gpu param passed = {gpu}")
            if torch.cuda.is_available():
                try:
                    print(f"[DEBUG] GPU: {torch.cuda.get_device_name(0)}")
                except Exception:
                    pass
            # safeguard: only enable gpu if both requested and CUDA is available
            self.gpu = bool(gpu and torch.cuda.is_available())
            print(f"[DEBUG] self.gpu set to = {self.gpu}")
        except Exception as e:
            print(f"[DEBUG] torch import/check failed: {e}")
            self.gpu = False
        self.diameter = diameter
        self.flow_threshold = flow_threshold
        self.cellprob_threshold = cellprob_threshold
        self.min_size = min_size
        self.channel_axis = channel_axis

        try:
            cache_key = (self.model_path, self.gpu)
            if cache_key not in CellposeAPI._model_cache:
                print("Loading model for first time...")
                CellposeAPI._model_cache[cache_key] = cellpose_models.CellposeModel(
                    gpu=self.gpu,
                    pretrained_model=self.model_path
                )
            self._model = CellposeAPI._model_cache[cache_key]
        except Exception as e:
            raise RuntimeError(f"Failed to load Cellpose model {self.model_path}: {e}")

        self._count = None
        self._out_image = None
        self.count_dct = {}
        self.color_dct = {1: 'red'}

    def _update_progress(self, value, message=""):
        if callable(self.progress_callback):
            try:
                self.progress_callback(value, message)
            except Exception:
                pass
        
        if hasattr(self, '_pbar'):
            increment = value - self._pbar_last
            if increment > 0:
                self._pbar.set_description(f"Cellpose [{message}]")
                self._pbar.update(increment)
                self._pbar_last = value

    def _image_to_numpy(self, img):
        arr = np.array(img)
        if arr.ndim == 3 and arr.shape[-1] == 4:
            arr = arr[..., :3]
        if arr.ndim == 3 and arr.shape[-1] == 1:
            arr = np.squeeze(arr, axis=-1)
        # If image ended up 2D, convert back to 3D RGB
        if arr.ndim == 2:
            arr = np.stack([arr, arr, arr], axis=-1)
        return arr

    def _predict(self):
        self._pbar = tqdm(total=100, desc="Cellpose", unit="%")
        self._pbar_last = 0
        
        try:
            self._update_progress(5, "Converting image...")
            img_arr = self._image_to_numpy(self.img)
            original_h, original_w = img_arr.shape[:2]
            self._update_progress(10, "Image converted")

            h, w = img_arr.shape[:2]
            scale = 1.0

            if img_arr.ndim == 2:
                channel_axis = None
            else:
                channel_axis = self.channel_axis if self.channel_axis is not None else -1
            self._update_progress(30, "Preparing model input")

            if self.diameter is not None:
                scaled_diameter = max(5, int(round(self.diameter * scale)))
            else:
                scaled_diameter = None

            if not self.gpu:
                try:
                    import torch
                    cpu_threads = os.cpu_count() or 1
                    torch.set_num_threads(cpu_threads)
                    print(f"[DEBUG] torch.set_num_threads({cpu_threads})")
                    self._update_progress(35, f"Using {cpu_threads} CPU threads")
                except Exception as e:
                    print(f"[DEBUG] torch.set_num_threads failed: {e}")

            self._update_progress(50, "Running model...")

            kwargs = dict(
                diameter=scaled_diameter,
                cellprob_threshold=self.cellprob_threshold,
                flow_threshold=self.flow_threshold,
                min_size=self.min_size,
                channel_axis=channel_axis,
                normalize=True,
                compute_masks=True,
            )
            kwargs = {k: v for k, v in kwargs.items() if v is not None}
            masks, flows, styles = self._model.eval(img_arr, **kwargs)

            self._update_progress(80, "Processing prediction output")
            if masks.ndim == 3:
                masks = masks[0]

            if masks.shape != (original_h, original_w):
                mask_pil = Image.fromarray(masks.astype(np.int32), mode='I')
                mask_pil = mask_pil.resize((original_w, original_h), Image.NEAREST)
                masks = np.array(mask_pil)
                print(f"Step 4b: Mask resized back to {masks.shape}")

            unique_labels = np.unique(masks)
            unique_labels = unique_labels[unique_labels > 0]
            self._count = len(unique_labels)
            print(f"Step 4: Done! Found {self._count} objects")

            class_dct = {int(label): 1 for label in unique_labels}
            self.count_dct = {1: self._count}

            print("Step 5: Building mask image and drawing boundaries...")
            mask_image = Image.fromarray(masks.astype(np.int32), mode='I')

            if self.annotate:
                self._out_image = highlight_boundary(
                    self.img,
                    mask_image,
                    width=4,
                    classes=1,
                    class_dct=class_dct,
                    colors=self.color_dct,
                )
                self._update_progress(95, "Annotation complete")
            else:
                self._out_image = None
                self._update_progress(95, "Skipping annotation")
            self._update_progress(100, "Complete")
        finally:
            self._pbar.close()

    def get(self):
        if self._count is None or self._out_image is None:
            self._predict()
        return self._count, self._out_image