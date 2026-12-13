from pathlib import Path
from PySide6.QtCore import Qt
from test_gui import app,wait
from test_cleaner import fixture
from gh3studio.gui import Window
from gh3studio.chartio import read_chart,write_chart

def test_set_aside_normal_and_ab_export(app,tmp_path):
    root=tmp_path/'pack'
    fixture(root/'normal',metadata={'Name':'Normal','Artist':'Band'})
    path=fixture(root/'odd',metadata={'Name':'Odd','Artist':'Band'})
    song=read_chart(path);song.signatures=[(0,7,8)];write_chart(song,path)
    w=Window();w.show();panel=w.cleaner
    panel.odd_meter_cleanup.setChecked(False)  # explicitly retain unresolved meters for A/B testing
    assert w.start_guided('clean',str(root));wait(w);app.processEvents()
    assert w.tabs.currentWidget() is panel
    assert panel.isVisible()
    index=next(i for i,r in enumerate(panel.rows) if r.get('meter_test'))
    assert panel.table.item(index,0).checkState()==Qt.Unchecked
    assert 'Set aside for time-signature testing' in panel.table.item(index,3).text()
    assert panel.meter_test_button.isVisible()
    panel.set_checked(True)
    assert panel.table.item(index,0).checkState()==Qt.Unchecked
    panel.filter.setCurrentIndex(4)
    assert not panel.table.isRowHidden(index)
    panel.output_path.setText(str(tmp_path/'out'));panel.approve.setChecked(True)
    panel.browse_export();wait(w)
    assert 'Set aside for time-signature testing' in (tmp_path/'out'/'cleanup.log').read_text(encoding='utf-8')
    panel.approve.setChecked(True);panel.meter_test_button.click();wait(w)
    assert len(list((tmp_path/'out'/'Time signature tests').glob('*/notes.chart')))==2
    w.close();app.processEvents()
