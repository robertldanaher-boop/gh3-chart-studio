import codecs
import pytest
from gh3studio.chartio import read_chart, write_chart
from gh3studio.service import load
from gh3studio.model import ChartError
from gh3studio.text_encoding import read_song_text

CHART = '[Song]\n{\n  Name = "Café"\n  Resolution = 192\n}\n[SyncTrack]\n{\n  0 = B 120000\n}\n[ExpertSingle]\n{\n  0 = N 0 0\n  96 = N 1 48\n}\n'
INI = '[song]\nname=Café\nartist=Björk\ndelay=0\n'

@pytest.mark.parametrize('encoding,bom', [('utf-8',b''),('utf-8',codecs.BOM_UTF8),('utf-16-le',codecs.BOM_UTF16_LE),('utf-16-be',codecs.BOM_UTF16_BE),('cp1252',b'')])
def test_chart_and_ini_encodings(tmp_path,encoding,bom):
    chart=tmp_path/'notes.chart'; ini=tmp_path/'song.ini'
    chart_bytes=bom+CHART.encode(encoding); ini_bytes=bom+INI.encode(encoding)
    chart.write_bytes(chart_bytes); ini.write_bytes(ini_bytes)
    song=load(chart)
    assert song.metadata['Name']=='Café' and song.metadata['Artist']=='Björk'
    out=tmp_path/'out.chart'; write_chart(song,out)
    assert read_chart(out).tracks==song.tracks
    assert read_chart(out).tempos==song.tempos
    assert out.read_bytes().decode('utf-8')
    assert chart.read_bytes()==chart_bytes and ini.read_bytes()==ini_bytes

@pytest.mark.parametrize('raw',[b'\xff\xfe\x00',b'\xef\xbb\xbf\xff',b'\x00abc',codecs.BOM_UTF32_LE+b'abc'])
def test_bad_text_reports_filename(tmp_path,raw):
    path=tmp_path/'song.ini'; path.write_bytes(raw)
    with pytest.raises(ChartError,match='song.ini'): read_song_text(path)

def test_mixed_real_world_encodings(tmp_path):
    chart=tmp_path/'notes.chart'; chart.write_bytes(CHART.encode('utf-8'))
    ini=tmp_path/'song.ini'; ini.write_bytes(INI.encode('utf-16'))
    song=load(chart)
    assert song.metadata['Name']=='Café'
    assert any('song.ini: decoded utf-16-le' in w for w in song.warnings)
