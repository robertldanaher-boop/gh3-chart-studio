from gh3studio.playback import GameHighway
from test_gui import app

def test_highway_hit_line_and_perspective(app):
    view=GameHighway();view.resize(600,400);view.position=10;view.shift=.1
    view.difficulty='Expert'
    assert view.lane_count()==5
    assert abs(view.project(9.9,2).y()-340)<.001
    assert view.project(11,2).y()<view.project(10,2).y()
    assert view.project(13,4).x()-view.project(13,0).x()<view.project(10,4).x()-view.project(10,0).x()
    view.difficulty='Medium';assert view.lane_count()==4
    view.difficulty='Easy';assert view.lane_count()==3
    view.close()
