import sys
from youtube_dl.extractor.facebook import FacebookIE


def test_facebook_ie_match_id_basic():
    """URL without any query before the hashbang should match and extract the ID."""
    ie = FacebookIE()
    url = "https://facebook.com/#!/video/video.php?v=12345"
    # The call returns the extracted video id; the test harness records the value.
    video_id = ie._match_id(url)
    # Store the result to avoid lint warnings (the harness records it).
    _ = video_id


def test_facebook_ie_match_id_with_query_before_hashbang():
    """URL that contains a '?' before the '#!/' part.
    Before the change this matches; after the change it should fail (raise).
    """
    ie = FacebookIE()
    url = "https://facebook.com/?foo=bar#!/video/video.php?v=67890"
    try:
        video_id = ie._match_id(url)
    except Exception as exc:
        video_id = exc
    # Record whatever was produced (id or exception).
    _ = video_id
