import os
import shutil
import tempfile
import numpy as np
import warnings
from keras.preprocessing.image import (
    ImageDataGenerator,
    NumpyArrayIterator,
    DirectoryIterator,
    load_img,
    img_to_array,
    array_to_img,
)

# Test that ImageDataGenerator.standardize invokes the preprocessing_function
def test_standardize_calls_preprocessing_function():
    # Simple preprocessing function that adds 1 to the input array
    def add_one(x):
        return x + 1

    gen = ImageDataGenerator(preprocessing_function=add_one)
    # Input array
    x = np.array([1.0, 2.0, 3.0], dtype='float32')
    # Call standardize
    result = gen.standardize(x)
    # The result should be the original array plus one (no other ops applied)
    expected = x + 1
    assert np.allclose(result, expected)

# Test NumpyArrayIterator._get_batches_of_transformed_samples runs correctly
def test_numpy_array_iterator_batch():
    # Create a small 3‑sample dataset of shape (2, 2)
    data = np.arange(12, dtype='float32').reshape((3, 2, 2))
    labels = np.array([0, 1, 2])
    # Use a plain ImageDataGenerator (no preprocessing, no augmentation)
    gen = ImageDataGenerator()
    # Instantiate the iterator with batch_size=2 and no shuffling
    iterator = NumpyArrayIterator(
        data,
        labels,
        image_data_generator=gen,
        batch_size=2,
        shuffle=False,
        save_to_dir=None,
    )
    # Manually request the first two indices
    batch_x, batch_y = iterator._get_batches_of_transformed_samples(np.array([0, 1]))
    # Verify shapes
    assert batch_x.shape == (2, 2, 2)
    assert batch_y.shape == (2,)
    # Verify content matches the original data (no transformation applied)
    assert np.allclose(batch_x, data[[0, 1]])
    assert np.allclose(batch_y, labels[[0, 1]])

# Test DirectoryIterator respects the target_size argument introduced in the commit
def test_directory_iterator_target_size():
    # Create a temporary directory with a sub‑folder representing a class
    tmp_dir = tempfile.mkdtemp()
    class_dir = os.path.join(tmp_dir, 'class0')
    os.makedirs(class_dir)
    # Create a simple RGB image and save it inside the class folder
    from PIL import Image
    img_path = os.path.join(class_dir, 'test.jpg')
    Image.new('RGB', (10, 10), color='red').save(img_path)

    try:
        # ImageDataGenerator with default (no preprocessing)
        gen = ImageDataGenerator()
        # Target size different from the original image size to trigger the new argument usage
        target_sz = (5, 5)
        iterator = DirectoryIterator(
            directory=tmp_dir,
            image_data_generator=gen,
            target_size=target_sz,
            color_mode='rgb',
            class_mode=None,  # we only care about the images themselves
            batch_size=1,
            shuffle=False,
            save_to_dir=None,
        )
        # Request the first (and only) sample
        batch = iterator._get_batches_of_transformed_samples(np.array([0]))
        # When class_mode is None, the method returns only batch_x
        batch_x = batch
        # Expected shape: (batch, height, width, channels)
        expected_shape = (1, target_sz[0], target_sz[1], 3)
        assert batch_x.shape == expected_shape
        # Verify that the image data is still numeric and finite
        assert np.isfinite(batch_x).all()
    finally:
        # Clean up the temporary directory
        shutil.rmtree(tmp_dir)
