from app.search import parse_query, build_excerpt


def test_parse_query_supports_quotes_and_include_exclude():
    include, exclude, phrases = parse_query('"short-term rental" +AED -hotel STR')
    assert "AED" in include
    assert "STR" in include
    assert "hotel" in exclude
    assert "short-term rental" in phrases


def test_build_excerpt_highlights_terms():
    excerpt = build_excerpt("AED devices improve cardiac outcomes", ["aed"])
    assert "**AED**" in excerpt
