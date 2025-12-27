"""
Мониторинг конкурентов - Desktop приложение на PyQt6
"""
import sys
import os
from pathlib import Path
from datetime import datetime
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTextEdit, QLineEdit, QFrame, QScrollArea,
    QFileDialog, QStackedWidget, QSplitter, QMessageBox, QProgressBar
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QSize
from PyQt6.QtGui import QPixmap, QFont, QIcon, QDragEnterEvent, QDropEvent, QShortcut, QKeySequence

from styles import DARK_THEME
from api_client import api_client


class WorkerThread(QThread):
    """Поток для выполнения API запросов"""
    finished = pyqtSignal(dict)
    error = pyqtSignal(str)
    
    def __init__(self, func, *args, **kwargs):
        super().__init__()
        self.func = func
        self.args = args
        self.kwargs = kwargs
    
    def run(self):
        try:
            result = self.func(*self.args, **self.kwargs)
            self.finished.emit(result)
        except Exception as e:
            self.error.emit(str(e))


class DropZone(QFrame):
    """Зона для drag & drop изображений"""
    fileDropped = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        self.setObjectName("uploadZone")
        self.setAcceptDrops(True)
        self.setMinimumHeight(280)
        
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(12)
        layout.setContentsMargins(24, 24, 24, 24)
        
        self.icon_label = QLabel("📁")
        self.icon_label.setStyleSheet("font-size: 56px; padding: 0px; margin: 0px;")
        self.icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.text_label = QLabel("Перетащите изображение или нажмите для выбора")
        self.text_label.setStyleSheet("color: #94a3b8; font-size: 15px; font-weight: 500; padding: 0px; margin: 0px;")
        self.text_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.text_label.setWordWrap(True)
        
        self.hint_label = QLabel("PNG, JPG, GIF, WEBP до 10MB")
        self.hint_label.setStyleSheet("color: #64748b; font-size: 13px; padding: 0px; margin: 0px;")
        self.hint_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.preview_label = QLabel()
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_label.setScaledContents(False)
        self.preview_label.hide()
        
        layout.addWidget(self.icon_label)
        layout.addWidget(self.text_label)
        layout.addWidget(self.hint_label)
        layout.addWidget(self.preview_label)
        
        self.selected_file = None
    
    def mousePressEvent(self, event):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Выберите изображение",
            "",
            "Изображения (*.png *.jpg *.jpeg *.gif *.webp)"
        )
        if file_path:
            self.set_file(file_path)
    
    def dragEnterEvent(self, event: QDragEnterEvent):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self.setStyleSheet("QFrame#uploadZone { border-color: #06b6d4; background-color: rgba(6, 182, 212, 0.1); }")
    
    def dragLeaveEvent(self, event):
        self.setStyleSheet("")
    
    def dropEvent(self, event: QDropEvent):
        self.setStyleSheet("")
        urls = event.mimeData().urls()
        if urls:
            file_path = urls[0].toLocalFile()
            if file_path.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp')):
                self.set_file(file_path)
    
    def set_file(self, file_path: str):
        self.selected_file = file_path
        
        # Показываем превью
        pixmap = QPixmap(file_path)
        if not pixmap.isNull():
            # Масштабируем с сохранением пропорций
            scaled_pixmap = pixmap.scaled(400, 300, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            self.preview_label.setPixmap(scaled_pixmap)
            self.preview_label.setFixedSize(scaled_pixmap.size())
            self.preview_label.show()
            self.icon_label.hide()
            self.text_label.setText(Path(file_path).name)
            self.text_label.setStyleSheet("color: #22d3ee; font-size: 14px; font-weight: 500; padding: 8px 0px;")
            self.hint_label.setText("Нажмите для замены")
            self.hint_label.setStyleSheet("color: #64748b; font-size: 12px;")
        
        self.fileDropped.emit(file_path)
    
    def clear(self):
        self.selected_file = None
        self.preview_label.hide()
        self.icon_label.show()
        self.text_label.setText("Перетащите изображение или нажмите для выбора")
        self.text_label.setStyleSheet("color: #94a3b8; font-size: 15px; font-weight: 500; padding: 0px; margin: 0px;")
        self.hint_label.setText("PNG, JPG, GIF, WEBP до 10MB")
        self.hint_label.setStyleSheet("color: #64748b; font-size: 13px; padding: 0px; margin: 0px;")


class ScoreCard(QFrame):
    """Карточка с оценкой (score)"""
    def __init__(self, score: int, label: str, max_score: int = 10):
        super().__init__()
        self.setObjectName("scoreCard")
        self.setFixedSize(200, 160)
        
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setContentsMargins(20, 24, 20, 24)
        layout.setSpacing(12)
        
        # Значение score
        score_label = QLabel(f"{score}/{max_score}")
        score_label.setObjectName("scoreValue")
        score_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        score_label.setStyleSheet("padding: 0px; margin: 0px;")
        
        # Прогресс-бар
        progress = QProgressBar()
        progress.setRange(0, max_score)
        progress.setValue(score)
        progress.setTextVisible(False)
        progress.setFixedHeight(6)
        progress.setStyleSheet("margin: 0px;")
        
        # Название метрики
        name_label = QLabel(label)
        name_label.setObjectName("scoreLabel")
        name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        name_label.setWordWrap(True)
        name_label.setStyleSheet("padding: 0px; margin: 0px;")
        
        layout.addWidget(score_label)
        layout.addWidget(progress)
        layout.addWidget(name_label)
        layout.addStretch()


class TechStackWidget(QFrame):
    """Виджет для отображения технологического стека"""
    def __init__(self, tech_stack: list):
        super().__init__()
        self.setObjectName("resultBlock")
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)
        
        title = QLabel("🔧 Технологический стек")
        title.setObjectName("sectionTitle")
        layout.addWidget(title)
        
        # Теги технологий в wrap layout
        tags_widget = QWidget()
        tags_layout = QVBoxLayout(tags_widget)
        tags_layout.setContentsMargins(0, 0, 0, 0)
        tags_layout.setSpacing(8)
        
        # Создаем строки тегов
        row_layout = QHBoxLayout()
        row_layout.setSpacing(8)
        row_layout.setContentsMargins(0, 0, 0, 0)
        
        for i, tech in enumerate(tech_stack[:12]):  # Максимум 12 тегов
            if i > 0 and i % 4 == 0:  # Новая строка каждые 4 тега
                tags_layout.addLayout(row_layout)
                row_layout = QHBoxLayout()
                row_layout.setSpacing(8)
                row_layout.setContentsMargins(0, 0, 0, 0)
            
            tag = QLabel(tech)
            tag.setStyleSheet("""
                background-color: rgba(6, 182, 212, 0.15);
                color: #22d3ee;
                padding: 8px 14px;
                border-radius: 8px;
                font-size: 13px;
                font-weight: 500;
                border: 1px solid rgba(34, 211, 238, 0.2);
            """)
            row_layout.addWidget(tag)
        
        if row_layout.count() > 0:
            tags_layout.addLayout(row_layout)
        
        tags_layout.addStretch()
        layout.addWidget(tags_widget)


class ResultBlock(QFrame):
    """Блок результата анализа"""
    def __init__(self, title: str, items: list, icon: str = "→"):
        super().__init__()
        self.setObjectName("resultBlock")
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(12)
        
        title_label = QLabel(title)
        title_label.setObjectName("sectionTitle")
        layout.addWidget(title_label)
        
        for item in items:
            item_widget = QWidget()
            item_layout = QHBoxLayout(item_widget)
            item_layout.setContentsMargins(0, 0, 0, 0)
            item_layout.setSpacing(12)
            
            icon_label = QLabel(icon)
            icon_label.setStyleSheet("color: #22d3ee; font-size: 16px; min-width: 20px;")
            icon_label.setAlignment(Qt.AlignmentFlag.AlignTop)
            
            item_label = QLabel(item)
            item_label.setWordWrap(True)
            item_label.setStyleSheet("color: #cbd5e1; font-size: 14px; line-height: 1.7; padding: 0px;")
            
            item_layout.addWidget(icon_label)
            item_layout.addWidget(item_label, stretch=1)
            
            layout.addWidget(item_widget)


class MainWindow(QMainWindow):
    """Главное окно приложения"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Мониторинг конкурентов | AI Ассистент")
        self.setMinimumSize(1200, 800)
        self.resize(1400, 900)
        
        # Применяем стили
        self.setStyleSheet(DARK_THEME)
        
        # Главный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Главный layout
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Sidebar
        self.setup_sidebar(main_layout)
        
        # Content area
        self.setup_content(main_layout)
        
        # Текущий worker
        self.current_worker = None
        
        # Горячие клавиши
        self.setup_shortcuts()
        
        # Проверяем подключение к серверу
        self.check_server_connection()
    
    def setup_shortcuts(self):
        """Настройка горячих клавиш"""
        # Ctrl+1, 2, 3, 4 для переключения вкладок
        for i in range(4):
            shortcut = QShortcut(QKeySequence(f"Ctrl+{i+1}"), self)
            shortcut.activated.connect(lambda idx=i: self.switch_tab(idx))
        
        # Ctrl+Enter для запуска анализа
        analyze_shortcut = QShortcut(QKeySequence("Ctrl+Return"), self)
        analyze_shortcut.activated.connect(self.trigger_current_analysis)
        
        # Esc для очистки результатов
        clear_shortcut = QShortcut(QKeySequence("Esc"), self)
        clear_shortcut.activated.connect(lambda: self.results_scroll.hide())
    
    def trigger_current_analysis(self):
        """Запустить анализ для текущей вкладки"""
        current_tab = self.stacked_widget.currentIndex()
        if current_tab == 0:  # Текст
            self.analyze_text()
        elif current_tab == 1:  # Изображение
            self.analyze_image()
        elif current_tab == 2:  # Парсинг
            self.parse_site()
    
    def setup_sidebar(self, parent_layout):
        """Создание боковой панели"""
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(280)
        
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Logo
        logo = QLabel("⚡ CompetitorAI")
        logo.setObjectName("logo")
        layout.addWidget(logo)
        
        # Navigation
        nav_widget = QWidget()
        nav_layout = QVBoxLayout(nav_widget)
        nav_layout.setContentsMargins(12, 16, 12, 16)
        nav_layout.setSpacing(4)
        
        self.nav_buttons = []
        nav_items = [
            ("📝 Анализ текста", 0),
            ("🖼️ Анализ изображений", 1),
            ("🌐 Парсинг сайта", 2),
            ("📋 История", 3)
        ]
        
        for text, index in nav_items:
            btn = QPushButton(text)
            btn.setObjectName("navButton")
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, idx=index: self.switch_tab(idx))
            nav_layout.addWidget(btn)
            self.nav_buttons.append(btn)
        
        self.nav_buttons[0].setChecked(True)
        
        nav_layout.addStretch()
        
        # Status
        self.status_label = QLabel("● Проверка подключения...")
        self.status_label.setStyleSheet("color: #f59e0b; padding: 20px 16px; font-size: 13px; font-weight: 500;")
        nav_layout.addWidget(self.status_label)
        
        layout.addWidget(nav_widget)
        parent_layout.addWidget(sidebar)
    
    def setup_content(self, parent_layout):
        """Создание области контента"""
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(48, 40, 48, 40)
        content_layout.setSpacing(0)
        
        # Header
        header = QWidget()
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 32)
        header_layout.setSpacing(8)
        
        title = QLabel("Мониторинг конкурентов")
        title.setObjectName("title")
        
        subtitle = QLabel("AI-ассистент для анализа конкурентной среды")
        subtitle.setObjectName("subtitle")
        
        header_layout.addWidget(title)
        header_layout.addWidget(subtitle)
        content_layout.addWidget(header)
        
        # Stacked widget для вкладок
        self.stacked_widget = QStackedWidget()
        
        # Добавляем вкладки
        self.stacked_widget.addWidget(self.create_text_tab())
        self.stacked_widget.addWidget(self.create_image_tab())
        self.stacked_widget.addWidget(self.create_parse_tab())
        self.stacked_widget.addWidget(self.create_history_tab())
        
        content_layout.addWidget(self.stacked_widget)
        
        # Results area
        self.results_scroll = QScrollArea()
        self.results_scroll.setWidgetResizable(True)
        self.results_scroll.hide()
        self.results_scroll.setFrameShape(QFrame.Shape.NoFrame)
        
        self.results_widget = QWidget()
        self.results_layout = QVBoxLayout(self.results_widget)
        self.results_layout.setContentsMargins(0, 0, 0, 0)
        self.results_layout.setSpacing(0)
        self.results_scroll.setWidget(self.results_widget)
        
        content_layout.addWidget(self.results_scroll)
        
        # Loading indicator
        self.loading_widget = QWidget()
        loading_layout = QVBoxLayout(self.loading_widget)
        loading_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        loading_layout.setSpacing(20)
        loading_layout.setContentsMargins(0, 0, 0, 0)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)  # Indeterminate
        self.progress_bar.setFixedWidth(320)
        
        self.loading_label = QLabel("Анализирую данные...")
        self.loading_label.setStyleSheet("color: #94a3b8; font-size: 16px; font-weight: 500; padding: 0px; margin: 0px;")
        self.loading_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        loading_layout.addWidget(self.progress_bar, alignment=Qt.AlignmentFlag.AlignCenter)
        loading_layout.addWidget(self.loading_label)
        
        self.loading_widget.hide()
        content_layout.addWidget(self.loading_widget)
        
        parent_layout.addWidget(content_widget)
    
    def create_text_tab(self) -> QWidget:
        """Вкладка анализа текста"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Card
        card = QFrame()
        card.setObjectName("card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(32, 32, 32, 32)
        card_layout.setSpacing(20)
        
        title = QLabel("Анализ текста конкурента")
        title.setObjectName("cardTitle")
        
        desc = QLabel("Вставьте текст с сайта конкурента, из рекламы или описания продукта")
        desc.setObjectName("cardDescription")
        desc.setWordWrap(True)
        
        self.text_input = QTextEdit()
        self.text_input.setPlaceholderText("Вставьте текст конкурента для анализа...\n\nНапример: описание продукта, текст с лендинга, рекламное объявление...")
        self.text_input.setMinimumHeight(240)
        
        # Кнопка и подсказка в одном layout
        button_layout = QVBoxLayout()
        button_layout.setSpacing(12)
        
        self.analyze_text_btn = QPushButton("⚡ Проанализировать")
        self.analyze_text_btn.setObjectName("primaryButton")
        self.analyze_text_btn.setToolTip("Ctrl+Enter для быстрого запуска")
        self.analyze_text_btn.clicked.connect(self.analyze_text)
        
        # Подсказка о горячих клавишах
        hint = QLabel("💡 Совет: нажмите Ctrl+Enter для анализа")
        hint.setStyleSheet("color: #64748b; font-size: 12px; font-style: italic;")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        button_layout.addWidget(self.analyze_text_btn)
        button_layout.addWidget(hint)
        
        card_layout.addWidget(title)
        card_layout.addWidget(desc)
        card_layout.addSpacing(8)
        card_layout.addWidget(self.text_input)
        card_layout.addLayout(button_layout)
        
        layout.addWidget(card)
        layout.addStretch()
        
        return widget
    
    def create_image_tab(self) -> QWidget:
        """Вкладка анализа изображений"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Card
        card = QFrame()
        card.setObjectName("card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(32, 32, 32, 32)
        card_layout.setSpacing(20)
        
        title = QLabel("Анализ изображений")
        title.setObjectName("cardTitle")
        
        desc = QLabel("Загрузите скриншот сайта, баннер или фото упаковки конкурента")
        desc.setObjectName("cardDescription")
        desc.setWordWrap(True)
        
        self.drop_zone = DropZone()
        
        self.analyze_image_btn = QPushButton("⚡ Проанализировать")
        self.analyze_image_btn.setObjectName("primaryButton")
        self.analyze_image_btn.clicked.connect(self.analyze_image)
        
        card_layout.addWidget(title)
        card_layout.addWidget(desc)
        card_layout.addSpacing(8)
        card_layout.addWidget(self.drop_zone)
        card_layout.addSpacing(8)
        card_layout.addWidget(self.analyze_image_btn)
        
        layout.addWidget(card)
        layout.addStretch()
        
        return widget
    
    def create_parse_tab(self) -> QWidget:
        """Вкладка парсинга сайта"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Card
        card = QFrame()
        card.setObjectName("card")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(32, 32, 32, 32)
        card_layout.setSpacing(20)
        
        title = QLabel("Парсинг сайта конкурента")
        title.setObjectName("cardTitle")
        
        desc = QLabel("Введите URL сайта для автоматического извлечения и анализа контента")
        desc.setObjectName("cardDescription")
        desc.setWordWrap(True)
        
        # URL input
        url_layout = QHBoxLayout()
        url_layout.setSpacing(0)
        
        prefix = QLabel("https://")
        prefix.setStyleSheet("""
            background-color: #1e293b;
            padding: 14px 18px;
            border: 2px solid #1e293b;
            border-right: none;
            border-radius: 12px 0 0 12px;
            color: #64748b;
            font-size: 14px;
            font-weight: 500;
        """)
        prefix.setFixedHeight(48)
        
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("example.com")
        
        url_layout.addWidget(prefix)
        url_layout.addWidget(self.url_input, stretch=1)
        
        self.parse_btn = QPushButton("⚡ Парсить и анализировать")
        self.parse_btn.setObjectName("primaryButton")
        self.parse_btn.clicked.connect(self.parse_site)
        
        card_layout.addWidget(title)
        card_layout.addWidget(desc)
        card_layout.addSpacing(8)
        card_layout.addLayout(url_layout)
        card_layout.addSpacing(8)
        card_layout.addWidget(self.parse_btn)
        
        layout.addWidget(card)
        layout.addStretch()
        
        return widget
    
    def create_history_tab(self) -> QWidget:
        """Вкладка истории"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # Header with clear button
        header = QHBoxLayout()
        
        title = QLabel("История запросов")
        title.setObjectName("cardTitle")
        
        self.clear_history_btn = QPushButton("🗑️ Очистить")
        self.clear_history_btn.setObjectName("secondaryButton")
        self.clear_history_btn.clicked.connect(self.clear_history)
        
        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.clear_history_btn)
        
        layout.addLayout(header)
        
        # History scroll area
        self.history_scroll = QScrollArea()
        self.history_scroll.setWidgetResizable(True)
        self.history_scroll.setFrameShape(QFrame.Shape.NoFrame)
        
        self.history_widget = QWidget()
        self.history_layout = QVBoxLayout(self.history_widget)
        self.history_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.history_layout.setContentsMargins(0, 0, 0, 0)
        self.history_layout.setSpacing(12)
        
        self.history_scroll.setWidget(self.history_widget)
        layout.addWidget(self.history_scroll)
        
        return widget
    
    def switch_tab(self, index: int):
        """Переключение вкладок"""
        for i, btn in enumerate(self.nav_buttons):
            btn.setChecked(i == index)
        
        self.stacked_widget.setCurrentIndex(index)
        self.results_scroll.hide()
        
        # Загружаем историю при переключении на вкладку
        if index == 3:
            self.load_history()
    
    def check_server_connection(self):
        """Проверка подключения к серверу"""
        if api_client.check_health():
            self.status_label.setText("● Система активна")
            self.status_label.setStyleSheet("color: #10b981; padding: 20px 16px; font-size: 13px; font-weight: 500;")
        else:
            self.status_label.setText("● Сервер недоступен")
            self.status_label.setStyleSheet("color: #ef4444; padding: 20px 16px; font-size: 13px; font-weight: 500;")
    
    def show_loading(self, message: str = "Анализирую данные..."):
        """Показать индикатор загрузки"""
        self.loading_label.setText(message)
        self.loading_widget.show()
        self.results_scroll.hide()
        
        # Отключаем кнопки
        self.analyze_text_btn.setEnabled(False)
        self.analyze_image_btn.setEnabled(False)
        self.parse_btn.setEnabled(False)
    
    def hide_loading(self):
        """Скрыть индикатор загрузки"""
        self.loading_widget.hide()
        
        # Включаем кнопки
        self.analyze_text_btn.setEnabled(True)
        self.analyze_image_btn.setEnabled(True)
        self.parse_btn.setEnabled(True)
    
    def show_results(self, analysis: dict, result_type: str = "text"):
        """Отображение результатов анализа"""
        # Очищаем предыдущие результаты
        while self.results_layout.count():
            child = self.results_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        # Заголовок с кнопкой экспорта
        header_widget = QWidget()
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(0, 0, 0, 24)
        header_layout.setSpacing(16)
        
        title = QLabel("📊 Результаты анализа")
        title.setObjectName("cardTitle")
        title.setStyleSheet("font-size: 22px; font-weight: 700; padding: 0px; margin: 0px;")
        
        export_btn = QPushButton("💾 Экспорт")
        export_btn.setObjectName("secondaryButton")
        export_btn.setFixedWidth(130)
        export_btn.clicked.connect(lambda: self.export_results(analysis, result_type))
        
        header_layout.addWidget(title)
        header_layout.addStretch()
        header_layout.addWidget(export_btn)
        
        self.results_layout.addWidget(header_widget)
        
        if result_type == "text" or result_type == "parse":
            # Метрики AI-консалтинга (если есть)
            if analysis.get("automation_score") or analysis.get("b2b_focus_score"):
                scores_container = QWidget()
                scores_layout = QHBoxLayout(scores_container)
                scores_layout.setSpacing(16)
                scores_layout.setContentsMargins(0, 0, 0, 16)
                
                if analysis.get("automation_score"):
                    score_card = ScoreCard(
                        analysis["automation_score"],
                        "Уровень автоматизации"
                    )
                    scores_layout.addWidget(score_card)
                
                if analysis.get("b2b_focus_score"):
                    score_card = ScoreCard(
                        analysis["b2b_focus_score"],
                        "Фокус на B2B"
                    )
                    scores_layout.addWidget(score_card)
                
                scores_layout.addStretch()
                self.results_layout.addWidget(scores_container)
            
            # Технологический стек
            if analysis.get("tech_stack") and len(analysis["tech_stack"]) > 0:
                tech_widget = TechStackWidget(analysis["tech_stack"])
                self.results_layout.addWidget(tech_widget)
            
            # Возможности интеграций
            if analysis.get("integration_capabilities") and len(analysis["integration_capabilities"]) > 0:
                block = ResultBlock("🔗 Возможности интеграций", analysis["integration_capabilities"], "→")
                self.results_layout.addWidget(block)
            
            # Региональное присутствие
            if analysis.get("regional_presence"):
                region_frame = QFrame()
                region_frame.setObjectName("resultBlock")
                region_layout = QVBoxLayout(region_frame)
                region_layout.setContentsMargins(24, 20, 24, 20)
                region_layout.setSpacing(12)
                
                region_title = QLabel("📍 Региональное присутствие")
                region_title.setObjectName("sectionTitle")
                
                region_text = QLabel(analysis["regional_presence"])
                region_text.setWordWrap(True)
                region_text.setStyleSheet("color: #cbd5e1; font-size: 14px; line-height: 1.7; padding: 0px; margin: 0px;")
                
                region_layout.addWidget(region_title)
                region_layout.addWidget(region_text)
                self.results_layout.addWidget(region_frame)
            
            # Сильные стороны
            if analysis.get("strengths"):
                block = ResultBlock("✅ Сильные стороны", analysis["strengths"])
                self.results_layout.addWidget(block)
            
            # Слабые стороны
            if analysis.get("weaknesses"):
                block = ResultBlock("⚠️ Слабые стороны", analysis["weaknesses"])
                self.results_layout.addWidget(block)
            
            # Уникальные предложения
            if analysis.get("unique_offers"):
                block = ResultBlock("⭐ Уникальные предложения", analysis["unique_offers"])
                self.results_layout.addWidget(block)
            
            # Рекомендации
            if analysis.get("recommendations"):
                block = ResultBlock("💡 Рекомендации", analysis["recommendations"])
                self.results_layout.addWidget(block)
            
            # Резюме
            if analysis.get("summary"):
                summary_frame = QFrame()
                summary_frame.setObjectName("resultBlock")
                summary_frame.setStyleSheet("QFrame#resultBlock { background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 rgba(6, 182, 212, 0.12), stop:1 rgba(139, 92, 246, 0.12)); border-left: 4px solid #8b5cf6; }")
                summary_layout = QVBoxLayout(summary_frame)
                summary_layout.setContentsMargins(24, 20, 24, 20)
                summary_layout.setSpacing(12)
                
                summary_title = QLabel("📝 Резюме")
                summary_title.setObjectName("sectionTitle")
                
                summary_text = QLabel(analysis["summary"])
                summary_text.setWordWrap(True)
                summary_text.setStyleSheet("color: #e2e8f0; font-size: 15px; line-height: 1.8; padding: 0px; margin: 0px;")
                
                summary_layout.addWidget(summary_title)
                summary_layout.addWidget(summary_text)
                self.results_layout.addWidget(summary_frame)
        
        elif result_type == "image":
            # Метрики (score cards)
            scores_container = QWidget()
            scores_layout = QHBoxLayout(scores_container)
            scores_layout.setSpacing(16)
            scores_layout.setContentsMargins(0, 0, 0, 16)
            
            if "visual_style_score" in analysis:
                score_card = ScoreCard(
                    analysis["visual_style_score"],
                    "Визуальный стиль"
                )
                scores_layout.addWidget(score_card)
            
            if "professional_appeal_score" in analysis:
                score_card = ScoreCard(
                    analysis["professional_appeal_score"],
                    "B2B привлекательность"
                )
                scores_layout.addWidget(score_card)
            
            scores_layout.addStretch()
            self.results_layout.addWidget(scores_container)
            
            # Описание
            if analysis.get("description"):
                desc_frame = QFrame()
                desc_frame.setObjectName("resultBlock")
                desc_layout = QVBoxLayout(desc_frame)
                desc_layout.setContentsMargins(24, 20, 24, 20)
                desc_layout.setSpacing(12)
                
                desc_title = QLabel("🖼️ Описание изображения")
                desc_title.setObjectName("sectionTitle")
                
                desc_text = QLabel(analysis["description"])
                desc_text.setWordWrap(True)
                desc_text.setStyleSheet("color: #cbd5e1; font-size: 14px; line-height: 1.7; padding: 0px; margin: 0px;")
                
                desc_layout.addWidget(desc_title)
                desc_layout.addWidget(desc_text)
                self.results_layout.addWidget(desc_frame)
            
            # Технологическая экспертиза
            if analysis.get("tech_credibility"):
                tech_frame = QFrame()
                tech_frame.setObjectName("resultBlock")
                tech_layout = QVBoxLayout(tech_frame)
                tech_layout.setContentsMargins(24, 20, 24, 20)
                tech_layout.setSpacing(12)
                
                tech_title = QLabel("🔬 Технологическая экспертиза")
                tech_title.setObjectName("sectionTitle")
                
                tech_text = QLabel(analysis["tech_credibility"])
                tech_text.setWordWrap(True)
                tech_text.setStyleSheet("color: #cbd5e1; font-size: 14px; line-height: 1.7; padding: 0px; margin: 0px;")
                
                tech_layout.addWidget(tech_title)
                tech_layout.addWidget(tech_text)
                self.results_layout.addWidget(tech_frame)
            
            # Анализ визуального стиля
            if analysis.get("visual_style_analysis"):
                style_frame = QFrame()
                style_frame.setObjectName("resultBlock")
                style_layout = QVBoxLayout(style_frame)
                style_layout.setContentsMargins(24, 20, 24, 20)
                style_layout.setSpacing(12)
                
                style_title = QLabel("🎨 Анализ визуального стиля")
                style_title.setObjectName("sectionTitle")
                
                style_text = QLabel(analysis["visual_style_analysis"])
                style_text.setWordWrap(True)
                style_text.setStyleSheet("color: #cbd5e1; font-size: 14px; line-height: 1.7; padding: 0px; margin: 0px;")
                
                style_layout.addWidget(style_title)
                style_layout.addWidget(style_text)
                self.results_layout.addWidget(style_frame)
            
            # Маркетинговые инсайты
            if analysis.get("marketing_insights"):
                block = ResultBlock("💡 Маркетинговые инсайты", analysis["marketing_insights"])
                self.results_layout.addWidget(block)
            
            # Рекомендации
            if analysis.get("recommendations"):
                block = ResultBlock("📋 Рекомендации", analysis["recommendations"])
                self.results_layout.addWidget(block)
        
        self.results_layout.addStretch()
        self.results_scroll.show()
    
    def show_error(self, message: str):
        """Показать сообщение об ошибке"""
        QMessageBox.critical(self, "Ошибка", message)
    
    # === API методы ===
    
    def analyze_text(self):
        """Анализ текста"""
        text = self.text_input.toPlainText().strip()
        
        if len(text) < 10:
            self.show_error("Введите текст минимум 10 символов")
            return
        
        self.show_loading("Анализирую текст...")
        
        self.current_worker = WorkerThread(api_client.analyze_text, text)
        self.current_worker.finished.connect(self.on_text_analysis_complete)
        self.current_worker.error.connect(lambda e: self.on_error(e))
        self.current_worker.start()
    
    def on_text_analysis_complete(self, result: dict):
        """Обработка результата анализа текста"""
        self.hide_loading()
        
        if result.get("success") and result.get("analysis"):
            self.show_results(result["analysis"], "text")
        else:
            self.show_error(result.get("error", "Неизвестная ошибка"))
    
    def analyze_image(self):
        """Анализ изображения"""
        if not self.drop_zone.selected_file:
            self.show_error("Выберите изображение для анализа")
            return
        
        self.show_loading("Анализирую изображение...")
        
        self.current_worker = WorkerThread(api_client.analyze_image, self.drop_zone.selected_file)
        self.current_worker.finished.connect(self.on_image_analysis_complete)
        self.current_worker.error.connect(lambda e: self.on_error(e))
        self.current_worker.start()
    
    def on_image_analysis_complete(self, result: dict):
        """Обработка результата анализа изображения"""
        self.hide_loading()
        
        if result.get("success") and result.get("analysis"):
            self.show_results(result["analysis"], "image")
        else:
            self.show_error(result.get("error", "Неизвестная ошибка"))
    
    def parse_site(self):
        """Парсинг сайта"""
        url = self.url_input.text().strip()
        
        if not url:
            self.show_error("Введите URL сайта")
            return
        
        self.show_loading("Загружаю и анализирую сайт...")
        
        self.current_worker = WorkerThread(api_client.parse_demo, url)
        self.current_worker.finished.connect(self.on_parse_complete)
        self.current_worker.error.connect(lambda e: self.on_error(e))
        self.current_worker.start()
    
    def on_parse_complete(self, result: dict):
        """Обработка результата парсинга"""
        self.hide_loading()
        
        if result.get("success") and result.get("data"):
            data = result["data"]
            if data.get("analysis"):
                self.show_results(data["analysis"], "parse")
            else:
                self.show_error("Не удалось проанализировать сайт")
        else:
            self.show_error(result.get("error", "Неизвестная ошибка"))
    
    def load_history(self):
        """Загрузка истории"""
        result = api_client.get_history()
        
        # Очищаем
        while self.history_layout.count():
            child = self.history_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()
        
        if result.get("items"):
            for item in result["items"]:
                frame = QFrame()
                frame.setObjectName("historyItem")
                layout = QHBoxLayout(frame)
                layout.setContentsMargins(16, 16, 16, 16)
                layout.setSpacing(16)
                
                # Иконка
                icons = {"text": "📝", "image": "🖼️", "parse": "🌐"}
                icon = QLabel(icons.get(item.get("request_type", ""), "📄"))
                icon.setStyleSheet("font-size: 28px; padding: 0px; margin: 0px; min-width: 32px;")
                icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
                
                # Контент
                content = QWidget()
                content_layout = QVBoxLayout(content)
                content_layout.setContentsMargins(0, 0, 0, 0)
                content_layout.setSpacing(6)
                
                type_labels = {"text": "Анализ текста", "image": "Анализ изображения", "parse": "Парсинг сайта"}
                type_label = QLabel(type_labels.get(item.get("request_type", ""), item.get("request_type", "")))
                type_label.setStyleSheet("color: #22d3ee; font-size: 13px; font-weight: 600; padding: 0px; margin: 0px;")
                
                summary = QLabel(item.get("request_summary", "")[:80] + "..." if len(item.get("request_summary", "")) > 80 else item.get("request_summary", ""))
                summary.setStyleSheet("color: #cbd5e1; font-size: 14px; padding: 0px; margin: 0px;")
                summary.setWordWrap(True)
                
                content_layout.addWidget(type_label)
                content_layout.addWidget(summary)
                
                # Время
                timestamp = item.get("timestamp", "")
                if timestamp:
                    try:
                        dt = datetime.fromisoformat(timestamp)
                        time_str = dt.strftime("%d.%m %H:%M")
                    except:
                        time_str = timestamp[:16]
                else:
                    time_str = ""
                
                time_label = QLabel(time_str)
                time_label.setStyleSheet("color: #64748b; font-size: 12px; padding: 0px; margin: 0px; min-width: 80px;")
                time_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop)
                
                layout.addWidget(icon)
                layout.addWidget(content, stretch=1)
                layout.addWidget(time_label)
                
                self.history_layout.addWidget(frame)
        else:
            empty_label = QLabel("📋 История пуста")
            empty_label.setStyleSheet("color: #64748b; font-size: 16px; padding: 60px;")
            empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.history_layout.addWidget(empty_label)
        
        self.history_layout.addStretch()
    
    def clear_history(self):
        """Очистка истории"""
        reply = QMessageBox.question(
            self,
            "Подтверждение",
            "Вы уверены, что хотите очистить историю?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            api_client.clear_history()
            self.load_history()
    
    def on_error(self, error: str):
        """Обработка ошибки"""
        self.hide_loading()
        self.show_error(error)
    
    def export_results(self, analysis: dict, result_type: str):
        """Экспорт результатов в JSON"""
        try:
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Сохранить результаты",
                f"analysis_{result_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                "JSON Files (*.json)"
            )
            
            if file_path:
                import json
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(analysis, f, ensure_ascii=False, indent=2)
                
                QMessageBox.information(
                    self,
                    "Успех",
                    f"Результаты сохранены в:\n{file_path}"
                )
        except Exception as e:
            self.show_error(f"Ошибка при экспорте: {str(e)}")


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

