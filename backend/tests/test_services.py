"""Tests for service layer."""

from app.services.feature_encoder import FeatureEncoder


def test_encode_experience():
    assert FeatureEncoder.encode_experience("应届") == 0
    assert FeatureEncoder.encode_experience("1-3年") == 1
    assert FeatureEncoder.encode_experience("3-5年") == 2
    assert FeatureEncoder.encode_experience("5-10年") == 3
    assert FeatureEncoder.encode_experience("10年以上") == 4
    assert FeatureEncoder.encode_experience("未知") == 2  # default


def test_encode_education():
    assert FeatureEncoder.encode_education("大专") == 1
    assert FeatureEncoder.encode_education("本科") == 2
    assert FeatureEncoder.encode_education("硕士") == 3
    assert FeatureEncoder.encode_education("博士") == 4
    assert FeatureEncoder.encode_education("不限") == 2
    assert FeatureEncoder.encode_education("未知") == 2  # default


def test_get_city_tier():
    assert FeatureEncoder.get_city_tier("北京") == 3
    assert FeatureEncoder.get_city_tier("杭州") == 2
    assert FeatureEncoder.get_city_tier("某小城市") == 1


def test_extract_tech_keywords():
    text = "精通Python和Java开发"
    keywords = FeatureEncoder.extract_tech_keywords(text)
    assert "Python" in keywords
    assert "Java" in keywords


def test_extract_tech_features():
    text = "Python Java"
    features = FeatureEncoder.extract_tech_features(text)
    assert len(features) == len(FeatureEncoder.TECH_KEYWORDS)
    python_idx = FeatureEncoder.TECH_KEYWORDS.index("Python")
    java_idx = FeatureEncoder.TECH_KEYWORDS.index("Java")
    assert features[python_idx] == 1
    assert features[java_idx] == 1
