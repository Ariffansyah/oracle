import pytest

def test_imagespipeline_expires():
    """Access the EXPIRES class attribute of ImagesPipeline.
    The recent commit changed its default from 90 to 0. Recording the
    returned value will show the difference between the two versions.
    """
    from scrapy.pipelines.images import ImagesPipeline
    # Directly return the class attribute; pytest will ignore the return
    # but the test harness records it.
    return ImagesPipeline.EXPIRES
