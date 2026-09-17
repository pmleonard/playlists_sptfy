import sys
from pathlib import Path

WEB_DIR = Path(__file__).resolve().parents[1] / "web"
if str(WEB_DIR) not in sys.path:
    sys.path.insert(0, str(WEB_DIR))

from genre_analysis import classify_genre, compute_dominant_genres  # noqa: E402


def _song(artist, tags=""):
    return {"artist": artist, "tags": tags}


def test_dominant_genre_is_most_common_tag_for_artist():
    songs = [
        _song("Artist", "rock"),
        _song("Artist", "rock"),
        _song("Artist", "pop"),
    ]
    assert compute_dominant_genres(songs) == {"Artist": "rock"}


def test_dominant_genre_omits_artists_with_no_genre_tagged_songs():
    songs = [_song("Artist", "2020s, goat")]
    assert compute_dominant_genres(songs) == {}


def test_classify_missing_when_artist_has_a_dominant_genre():
    dominant = {"Artist": "rock"}
    assert classify_genre(_song("Artist", ""), dominant) == "missing"


def test_classify_missing_even_when_artist_has_no_dominant_genre():
    # Regression: an artist whose ENTIRE catalog lacks a genre tag has no
    # entry in `dominant` at all. These songs must still be flagged as
    # "missing" (with no proposed suggestion) rather than silently
    # excluded from the Genres tab — see genre_review_routes.py's
    # `proposed_genre` being None-safe on both the apply-bulk route and
    # the frontend's <select> default.
    dominant: dict[str, str] = {}
    song = _song("beabadoobee", "2020s, goat, new_tunes_share")
    assert classify_genre(song, dominant) == "missing"


def test_classify_mismatch_when_single_tag_differs_from_dominant():
    dominant = {"Artist": "rock"}
    assert classify_genre(_song("Artist", "pop"), dominant) == "mismatch"


def test_classify_no_anomaly_when_single_tag_matches_dominant():
    dominant = {"Artist": "rock"}
    assert classify_genre(_song("Artist", "rock"), dominant) is None


def test_classify_multiple_when_two_or_more_genre_tags_present():
    dominant: dict[str, str] = {}
    assert classify_genre(_song("Artist", "rock, pop"), dominant) == "multiple"
