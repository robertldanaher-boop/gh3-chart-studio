"""Song queue with a stable source model and an independently sorted/filtered view.

Worker results, check marks and metadata decisions always use source row indexes.
The Qt view and mouse events use proxy indexes. No header sections are moved,
and filtering is committed once per batch instead of hiding hundreds of sections.
"""
from PySide6.QtCore import Qt, QModelIndex, QSortFilterProxyModel, Signal
from PySide6.QtGui import QStandardItemModel
from PySide6.QtWidgets import QTableView


class QueueProxy(QSortFilterProxyModel):
    def __init__(self,parent):
        super().__init__(parent)
        self.hidden=set()
        self.ranks={}
        self.setDynamicSortFilter(False)

    def filterAcceptsRow(self,source_row,source_parent):
        return source_row not in self.hidden

    def lessThan(self,left,right):
        return self.ranks.get(left.row(),left.row()) < self.ranks.get(right.row(),right.row())


class SongQueueTable(QTableView):
    itemChanged=Signal(object)
    currentCellChanged=Signal(int,int,int,int)
    cellDoubleClicked=Signal(int,int)

    def __init__(self,rows,columns):
        super().__init__()
        self.setObjectName('songQueue')
        # Use a square, opaque table surface instead of the rounded, inherited
        # item-view border. The native Qt delegate owns the row drawing.
        self.setStyleSheet('QTableView#songQueue { border-radius: 0px; background: #0d1520; alternate-background-color: #142130; }')
        self.source=QStandardItemModel(rows,columns,self)
        self.proxy=QueueProxy(self)
        self.proxy.setSourceModel(self.source)
        self.setModel(self.proxy)
        self.horizontalHeader().setSectionsClickable(True)
        self.setVerticalScrollMode(QTableView.ScrollPerPixel)
        self._visibility_dirty=False
        self.source.itemChanged.connect(self.itemChanged.emit)
        self.selectionModel().currentChanged.connect(self._current_changed)
        self.doubleClicked.connect(self._double_clicked)

    def source_index(self,index):
        return self.proxy.mapToSource(index)

    def view_index(self,row,column=0):
        return self.proxy.mapFromSource(self.source.index(row,column))

    def _current_changed(self,current,previous):
        old=self.source_index(previous);new=self.source_index(current)
        self.currentCellChanged.emit(new.row(),new.column(),old.row(),old.column())

    def _double_clicked(self,index):
        source=self.source_index(index)
        if source.isValid():self.cellDoubleClicked.emit(source.row(),source.column())

    def setHorizontalHeaderLabels(self,labels):
        self.source.setHorizontalHeaderLabels(labels)

    def rowCount(self):
        return self.source.rowCount()

    def columnCount(self):
        return self.source.columnCount()

    def setRowCount(self,count):
        if count==0:
            self.proxy.hidden.clear()
            self.proxy.ranks.clear()
            self._visibility_dirty=False
        self.source.setRowCount(count)

    def item(self,row,column):
        return self.source.item(row,column)

    def setItem(self,row,column,item):
        self.source.setItem(row,column,item)

    def sort_source_rows(self,order):
        current,column=self.currentRow(),self.currentColumn()
        self.proxy.ranks={row:rank for rank,row in enumerate(order)}
        self.proxy.invalidate()
        self.proxy.sort(0,Qt.AscendingOrder)
        if current>=0 and self.currentRow()!=current and not self.isRowHidden(current):
            self.setCurrentCell(current,column)

    def setRowHidden(self,row,hidden):
        previous=row in self.proxy.hidden
        if hidden:self.proxy.hidden.add(row)
        else:self.proxy.hidden.discard(row)
        if previous!=hidden:self._visibility_dirty=True

    def isRowHidden(self,row):
        return row in self.proxy.hidden

    def apply_visibility(self):
        if self._visibility_dirty:
            self._visibility_dirty=False
            self.proxy.invalidateFilter()

    def first_source_row(self):
        return self.source_index(self.proxy.index(0,0)).row()

    def currentRow(self):
        return self.source_index(self.currentIndex()).row()

    def currentColumn(self):
        return self.currentIndex().column()

    def setCurrentCell(self,row,column):
        self.setCurrentIndex(self.view_index(row,column) if row>=0 and column>=0 else QModelIndex())

    def selectRow(self,row):
        index=self.view_index(row)
        if index.isValid():super().selectRow(index.row())
