from PyQt5.QtCore import QThread, pyqtSignal, pyqtSlot

class GenerateReportsThreadGlobal(QThread):
    progress_update = pyqtSignal(int)
    resultReport = pyqtSignal(tuple)

    def __init__(self, funcion_exportar, parent=None):
        super().__init__(parent)
        # Recibe CUALQUIER función que devuelva el resultado del Excel
        self.funcion_exportar = funcion_exportar 

    @pyqtSlot()
    def run(self):
        QThread.currentThread().setPriority(QThread.LowPriority)
        # Ejecuta la función que le pasaron sin preguntar qué es
        result = self.funcion_exportar(self.progress_update) 
        self.resultReport.emit(result)