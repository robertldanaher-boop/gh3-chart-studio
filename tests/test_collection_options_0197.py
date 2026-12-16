"""Regression checks for option-specific inspection, audio planning and cancellation."""
from PySide6.QtCore import Qt
from gh3studio import cleaner_gui
from gh3studio.chartio import read_chart,write_chart
from gh3studio.gui import Window
from gh3studio.cleaner_gui import compatibility_affected
from test_gui import app,wait
from test_cleaner import fixture


def test_compatibility_categories_are_independent():
    cases=[
        ('strip_guitar_sysex','Guitar SysEx mechanics are unsupported','remove unsupported guitar MIDI SysEx'),
        ('neutralize_odd_meters','Time signature 7/8 has no exact x/4 equivalent','neutralize unsupported meter to 4/4'),
        ('reduce_dense','GH3 Wii fret gems over 3500','reduce high-density GH3 Wii track'),
    ]
    for option,error,action in cases:
        for row in ({'errors':[error]}, {'changes':[{'action':action}]}):
            assert compatibility_affected(row,option)
            assert all(not compatibility_affected(row,other) for other,_,_ in cases if other!=option)
    assert compatibility_affected({'meter_test':['7/8']},'neutralize_odd_meters')


def test_audio_toggle_does_not_inspect_and_preserves_review(app,tmp_path,monkeypatch):
    root=tmp_path/'pack'
    path=fixture(root/'Artist - Song',metadata={'Name':'Song','Artist':'Artist'})
    import numpy as np
    import soundfile as sf
    (path.parent/'song.wav').unlink()
    sf.write(path.parent/'song.ogg',np.zeros((4410,2)),44100,format='OGG',subtype='VORBIS')
    w=Window();w.show();panel=w.cleaner
    w.tabs.setCurrentWidget(panel);panel.scan(root);wait(w)
    row=panel.rows[0];song=row['song'];assert song is not None
    panel.table.item(0,0).setCheckState(Qt.Unchecked)
    panel.approve.setChecked(True)
    def unexpected(*args,**kwargs):
        raise AssertionError('Audio toggle must not inspect source files')
    monkeypatch.setattr(cleaner_gui,'inspect_chart',unexpected)
    monkeypatch.setattr(cleaner_gui,'inspect_groups',unexpected)
    monkeypatch.setattr(cleaner_gui,'discover_charts',unexpected)
    before=list(row['changes'])
    panel.keep_audio.setChecked(False)
    assert not w.busy() and panel.rows[0] is row and row['song'] is song
    assert any(c['action']=='set audio tag from song details' for c in row['changes'])
    assert not panel.approve.isChecked()
    assert panel.table.item(0,0).checkState()==Qt.Unchecked
    panel.keep_audio.setChecked(True)
    assert row['changes']==before
    assert 'no files reread' in panel.status.text()
    w.close();app.processEvents()


def test_meter_toggle_inspects_only_affected_and_restores_blocker(app,tmp_path,monkeypatch):
    root=tmp_path/'pack'
    fixture(root/'Artist - Normal',metadata={'Name':'Normal','Artist':'Artist'})
    odd=fixture(root/'Artist - Odd',metadata={'Name':'Odd','Artist':'Artist'})
    song=read_chart(odd);song.signatures=[(0,7,8)];write_chart(song,odd)
    w=Window();w.show();panel=w.cleaner
    w.tabs.setCurrentWidget(panel);panel.odd_meter_cleanup.setChecked(False);panel.scan(root);wait(w)
    normal=next(r for r in panel.rows if r['path']!=str(odd))
    calls=[];real=cleaner_gui.inspect_chart
    def inspect(path,*args,**kwargs):
        calls.append((path,kwargs.get('audio')))
        return real(path,*args,**kwargs)
    monkeypatch.setattr(cleaner_gui,'inspect_chart',inspect)
    panel.sysex_cleanup.setChecked(True)
    assert not hasattr(panel,'dense_cleanup')  # automatic thinning is no longer offered in the GUI
    assert calls==[] and not w.busy()
    panel.odd_meter_cleanup.setChecked(True)
    assert calls==[] and not w.busy() and not panel.export_button.isEnabled()
    panel.apply_settings_button.click();wait(w)
    assert calls==[(str(odd),None)]
    assert any(r is normal for r in panel.rows)
    assert not next(r for r in panel.rows if r['path']==str(odd))['errors']
    panel.odd_meter_cleanup.setChecked(False)
    assert not w.busy()
    panel.apply_settings_button.click();wait(w)
    assert calls==[(str(odd),None),(str(odd),None)]
    assert next(r for r in panel.rows if r['path']==str(odd))['meter_test']
    # A cancelled option change must not allow results from an older policy.
    monkeypatch.setattr(w,'run_job',lambda label,work,ready,cancellable:ready(work(lambda:True)))
    panel.odd_meter_cleanup.setChecked(True)
    panel.apply_settings_button.click()
    assert panel.odd_meter_cleanup.isChecked() and panel.settings_pending()
    assert not panel.export_button.isEnabled()
    assert next(r for r in panel.rows if r['path']==str(odd))['meter_test']
    assert 'cancelled' in panel.status.text()
    w.close();app.processEvents()
