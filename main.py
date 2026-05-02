import sys
import os

from PyQt5.QtWidgets import QApplication, QMessageBox
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

from database import DatabaseConnection, DatabaseOperations
from core import NoteService, LinkService, MarkdownParser
from ui import MainWindow
from sample_data import create_sample_data
import config


def setup_database():
    db_path = str(config.DB_PATH)
    db_connection = DatabaseConnection(db_path)
    return db_connection


def initialize_sample_data(db_ops: DatabaseOperations):
    existing_notes = db_ops.get_all_notes()
    if not existing_notes:
        create_sample_data(db_ops, overwrite=False)
        return True
    return False


def main():
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps)
    
    app = QApplication(sys.argv)
    
    app.setStyle('Fusion')
    
    font = QFont(config.FONT_FAMILY, config.FONT_SIZE)
    app.setFont(font)
    
    try:
        db_connection = setup_database()
        db_ops = DatabaseOperations(db_connection)
        note_service = NoteService(db_ops)
        link_service = LinkService(db_ops)
        markdown_parser = MarkdownParser(link_service)
        
        sample_created = initialize_sample_data(db_ops)
        
        window = MainWindow(note_service, link_service, markdown_parser)
        window.show()
        
        if sample_created:
            QMessageBox.information(
                window,
                '欢迎使用',
                '欢迎使用本地知识库！\n\n已为您创建了几条示例笔记，您可以：\n'
                '• 浏览左侧的笔记列表\n'
                '• 查看 [[如何使用双向链接]] 了解核心功能\n'
                '• 尝试创建自己的笔记'
            )
        
        sys.exit(app.exec_())
        
    except Exception as e:
        print(f'错误: {e}')
        import traceback
        traceback.print_exc()
        
        QMessageBox.critical(
            None,
            '程序错误',
            f'程序启动时发生错误:\n{str(e)}\n\n请检查依赖是否正确安装。'
        )
        sys.exit(1)


if __name__ == '__main__':
    main()
