from app.services.parser import parse_tire_text


def test_standard_size():
    r = parse_tire_text("205/55R16 91V")
    assert (r.width, r.aspect_ratio, r.rim_diameter) == (205, 55, 16)
    assert (r.load_index, r.speed_rating) == (91, "V")


def test_spaces_and_lowercase():
    r = parse_tire_text("205 / 55 r 16 91 v")
    assert (r.width, r.rim_diameter, r.load_index, r.speed_rating) == (205, 16, 91, "V")


def test_zr_format():
    r = parse_tire_text("225/45ZR17 94Y")
    assert (r.width, r.aspect_ratio, r.rim_diameter) == (225, 45, 17)
    assert (r.load_index, r.speed_rating) == (94, "Y")


def test_text_around_size():
    r = parse_tire_text("MICHELIN PRIMACY 4 205/55R16 91V XL")
    assert r.width == 205 and r.load_index == 91


def test_ocr_confuses_zero_with_o():
    r = parse_tire_text("2O5/55R16 91V")
    assert r.width == 205


def test_load_and_speed_in_separate_segment():
    r = parse_tire_text("205/55R16 TUBELESS 91V")
    assert (r.width, r.load_index, r.speed_rating) == (205, 91, "V")


def test_size_without_load_and_speed():
    r = parse_tire_text("205/55R16")
    assert r.width == 205
    assert r.load_index is None and r.speed_rating is None


def test_invalid_speed_rating_is_ignored():
    r = parse_tire_text("205/55R16 91X")
    assert r.load_index == 91 and r.speed_rating is None


def test_unrealistic_rim_rejected_but_size_kept():
    r = parse_tire_text("205/55R99 91V")
    assert r.width == 205 and r.aspect_ratio == 55
    assert r.rim_diameter is None


def test_garbage_text():
    r = parse_tire_text("HELLO WORLD")
    assert r.width is None and r.rim_diameter is None


def test_real_photo_rim_misread_keeps_width_and_aspect():
    r = parse_tire_text("SNE 215/55810 M4")
    assert (r.width, r.aspect_ratio) == (215, 55)
    assert r.rim_diameter is None


def test_real_photo_rim_in_separate_segment():
    r = parse_tire_text("R2O VX 255/45 HO3 26")
    assert (r.width, r.aspect_ratio, r.rim_diameter) == (255, 45, 20)