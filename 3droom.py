import sys
import numpy as np
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                               QHBoxLayout, QPushButton, QSlider, QLabel,
                               QGroupBox, QSpinBox, QCheckBox, QComboBox, QDoubleSpinBox)
from PySide6.QtOpenGLWidgets import QOpenGLWidget
from PySide6.QtCore import Qt, QTimer, QElapsedTimer
from OpenGL.GL import *
from OpenGL.GLU import *
import math


class SoundSource:
    """Класс для представления источника звука"""

    def __init__(self, x, y, z, color=(1, 0, 0), frequency=440):
        self.position = np.array([x, y, z], dtype=np.float32)
        self.color = color
        self.frequency = frequency  # Частота в Гц
        self.amplitude = 1.0
        self.phase = 0.0
        self.wave_speed = 340.0  # Скорость звука в м/с
        self.wavelength = self.wave_speed / self.frequency
        self.wave_number = 2 * math.pi / self.wavelength
        self.is_active = True

        # Для анимации волновых фронтов
        self.wave_fronts = []  # Список активных волновых фронтов
        self.max_waves = 10  # Максимальное количество одновременно отображаемых волн
        self.wave_speed_factor = 1.0  # Скорость распространения волн

        # Параметры визуализации
        self.wave_opacity = 0.7
        self.show_waves = True

    def update(self, dt):
        """Обновление источника и его волновых фронтов"""
        # Обновление фазы
        self.phase += 2 * math.pi * self.frequency * dt
        self.phase %= 2 * math.pi

        # Обновление существующих волновых фронтов
        for wave in self.wave_fronts[:]:
            wave['radius'] += self.wave_speed * dt * self.wave_speed_factor
            wave['opacity'] -= dt * 0.5  # Постепенное затухание

            # Удаляем слишком далекие или прозрачные волны
            if wave['radius'] > 10 or wave['opacity'] <= 0:
                self.wave_fronts.remove(wave)

        # Генерация новых волновых фронтов с интервалом, зависящим от частоты
        wave_interval = 1.0 / self.frequency * 2  # Каждая вторая волна
        current_time = QTimer().remainingTime() / 1000.0

        if len(self.wave_fronts) < self.max_waves:
            # Создаем новую волну
            new_wave = {
                'radius': 0.0,
                'opacity': self.wave_opacity,
                'thickness': 0.05,
                'speed': self.wave_speed * self.wave_speed_factor,
                'creation_time': current_time
            }
            self.wave_fronts.append(new_wave)

    def draw(self):
        """Отрисовка источника и его волновых фронтов"""
        if not self.is_active:
            return

        glPushMatrix()
        glTranslatef(*self.position)

        # Рисуем источник звука (сфера с пульсацией)
        pulse_factor = 0.7 + 0.3 * math.sin(self.phase * 2)

        glColor3f(*self.color)
        glPushMatrix()
        glScalef(0.08 * pulse_factor, 0.08 * pulse_factor, 0.08 * pulse_factor)

        quadric = gluNewQuadric()
        gluSphere(quadric, 1.0, 16, 16)
        gluDeleteQuadric(quadric)

        glPopMatrix()

        # Рисуем волновые фронты
        if self.show_waves:
            self.draw_wave_fronts()

        glPopMatrix()

    def draw_wave_fronts(self):
        """Отрисовка анимированных волновых фронтов"""
        if not self.wave_fronts:
            return

        # Включаем прозрачность для волн
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glDisable(GL_LIGHTING)  # Отключаем освещение для волн

        # Рисуем каждый волновой фронт
        for i, wave in enumerate(self.wave_fronts):
            radius = wave['radius']
            opacity = wave['opacity']

            # Цвет волны - немного светлее основного цвета источника
            wave_color = (
                min(1.0, self.color[0] * 1.2),
                min(1.0, self.color[1] * 1.2),
                min(1.0, self.color[2] * 1.2),
                opacity * 0.7
            )

            # Толщина линии зависит от амплитуды и затухания
            line_width = 2.0 * (1.0 - radius / 15.0) * self.amplitude
            glLineWidth(max(1.0, line_width))

            # Цвет волны
            glColor4f(*wave_color)

            # Рисуем волновой фронт как круг
            glBegin(GL_LINE_LOOP)
            segments = 72  # Количество сегментов в круге

            for segment in range(segments):
                angle = 2 * math.pi * segment / segments
                x = radius * math.cos(angle)
                z = radius * math.sin(angle)
                glVertex3f(x, 0.01, z)  # Немного выше пола

            glEnd()

            # Дополнительный внутренний круг для объема
            if radius > 0.3:
                glColor4f(wave_color[0], wave_color[1], wave_color[2], opacity * 0.3)
                glBegin(GL_LINE_LOOP)

                inner_radius = radius * 0.9
                for segment in range(segments // 2):  # Меньше сегментов для внутреннего круга
                    angle = 2 * math.pi * segment / (segments // 2)
                    x = inner_radius * math.cos(angle)
                    z = inner_radius * math.sin(angle)
                    glVertex3f(x, 0.01, z)

                glEnd()

        # Восстанавливаем настройки
        glEnable(GL_LIGHTING)
        glDisable(GL_BLEND)


class WaveAnimationManager:
    """Менеджер для управления анимацией волн"""

    def __init__(self):
        self.global_time = 0.0
        self.wave_speed_multiplier = 1.0
        self.show_interference_patterns = False
        self.wave_resolution = 72  # Количество сегментов в круге

        # Эффекты
        self.show_ripple_effect = True
        self.show_wave_trails = False
        self.wave_trail_length = 5

    def update(self, dt):
        """Обновление глобального времени"""
        self.global_time += dt

    def draw_interaction_effects(self, sources):
        """Рисуем эффекты взаимодействия волн"""
        if not self.show_interference_patterns or len(sources) < 2:
            return

        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glDisable(GL_LIGHTING)

        active_sources = [s for s in sources if s.is_active]

        # Для каждой пары источников
        for i in range(len(active_sources)):
            for j in range(i + 1, len(active_sources)):
                s1 = active_sources[i]
                s2 = active_sources[j]

                # Рисуем линии между источниками в моменты совпадения фаз
                phase_diff = abs(s1.phase - s2.phase)
                if phase_diff < 0.1:  # Волны почти в фазе
                    # Мерцающая линия между источниками
                    intensity = 0.5 + 0.5 * math.sin(self.global_time * 10)

                    glLineWidth(3.0)
                    glColor4f(1, 1, 0, intensity * 0.5)

                    glBegin(GL_LINES)
                    glVertex3f(s1.position[0], s1.position[1], s1.position[2])
                    glVertex3f(s2.position[0], s2.position[1], s2.position[2])
                    glEnd()

        glEnable(GL_LIGHTING)
        glDisable(GL_BLEND)


class Room3DWidget(QOpenGLWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.room_size = [8.0, 4.0, 8.0]  # Увеличил комнату
        self.camera_angle_x = 30
        self.camera_angle_y = -45
        self.camera_distance = 18  # Увеличил дистанцию камеры
        self.last_mouse_pos = None

        # Таймер для 60 FPS
        self.timer = QTimer()
        self.timer.timeout.connect(self.update)
        self.timer.start(16)  # ~60 FPS

        # Таймер для анимации физики (60 FPS)
        self.physics_timer = QTimer()
        self.physics_timer.timeout.connect(self.update_physics)
        self.physics_timer.start(16)  # ~60 FPS

        # Измеритель FPS
        self.fps_timer = QElapsedTimer()
        self.fps_timer.start()
        self.frame_count = 0
        self.fps = 0

        # Источники звука с разными частотами
        self.sound_sources = [
            SoundSource(-2.0, 1.5, -2.0, color=(1, 0.2, 0.2), frequency=440),  # Красный - 440 Гц
            SoundSource(2.0, 1.5, 2.0, color=(0.2, 1, 0.2), frequency=554.37),  # Зеленый - 554.37 Гц (до#)
            SoundSource(0, 1.5, 0, color=(0.2, 0.2, 1), frequency=659.25),  # Синий - 659.25 Гц (ми)
        ]

        # Настраиваем параметры источников
        for i, source in enumerate(self.sound_sources):
            source.wave_opacity = 0.8 - i * 0.1  # Разная прозрачность
            source.max_waves = 8 + i * 2  # Разное количество волн

        # Менеджер анимации
        self.wave_manager = WaveAnimationManager()

        # Display lists для оптимизации
        self.room_display_list = None
        self.axes_display_list = None

        # Настройки отображения
        self.show_grid = True
        self.show_axes = True
        self.show_walls = True

        # Освещение
        self.light_position = [5, 10, 5]

        self.setFocusPolicy(Qt.StrongFocus)
        self.setMouseTracking(True)

    def initializeGL(self):
        # Включение функций OpenGL
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glEnable(GL_LIGHTING)
        glEnable(GL_LIGHT0)
        glEnable(GL_LIGHT1)
        glEnable(GL_COLOR_MATERIAL)
        glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)

        # Настройка основного света
        glLightfv(GL_LIGHT0, GL_POSITION, [5, 10, 5, 1])
        glLightfv(GL_LIGHT0, GL_AMBIENT, [0.2, 0.2, 0.2, 1])
        glLightfv(GL_LIGHT0, GL_DIFFUSE, [0.9, 0.9, 0.9, 1])
        glLightfv(GL_LIGHT0, GL_SPECULAR, [1.0, 1.0, 1.0, 1])

        # Настройка дополнительного света (для источников)
        glLightfv(GL_LIGHT1, GL_POSITION, [0, 5, 0, 1])
        glLightfv(GL_LIGHT1, GL_DIFFUSE, [0.5, 0.5, 0.5, 1])
        glLightfv(GL_LIGHT1, GL_SPECULAR, [0.3, 0.3, 0.3, 1])

        # Материал для комнаты
        glMaterialfv(GL_FRONT, GL_SPECULAR, [0.3, 0.3, 0.3, 1])
        glMaterialf(GL_FRONT, GL_SHININESS, 30.0)

        # Материал для источников (более блестящий)
        glMaterialfv(GL_FRONT, GL_SPECULAR, [0.8, 0.8, 0.8, 1])
        glMaterialf(GL_FRONT, GL_SHININESS, 100.0)

        # Очистка
        glClearColor(0.02, 0.02, 0.05, 1.0)  # Очень темный синий фон

        # Создание display lists для оптимизации
        self.create_display_lists()

    def create_display_lists(self):
        """Создание display lists для статических объектов"""
        # Комната
        self.room_display_list = glGenLists(1)
        glNewList(self.room_display_list, GL_COMPILE)
        self.draw_room_geometry()
        glEndList()

        # Оси координат
        self.axes_display_list = glGenLists(1)
        glNewList(self.axes_display_list, GL_COMPILE)
        self.draw_axes_geometry()
        glEndList()

    def draw_room_geometry(self):
        """Геометрия комнаты"""
        w, h, d = self.room_size
        w2, h2, d2 = w / 2, h / 2, d / 2

        glEnable(GL_BLEND)

        # Пол (темный с легким отражением)
        glBegin(GL_QUADS)
        glColor4f(0.1, 0.1, 0.15, 0.9)
        glNormal3f(0, 1, 0)
        glVertex3f(-w2, -h2, -d2)
        glVertex3f(-w2, -h2, d2)
        glVertex3f(w2, -h2, d2)
        glVertex3f(w2, -h2, -d2)
        glEnd()

        # Задняя стена (полупрозрачная)
        if self.show_walls:
            glBegin(GL_QUADS)
            glColor4f(0.08, 0.08, 0.12, 0.4)
            glNormal3f(0, 0, 1)
            glVertex3f(-w2, -h2, -d2)
            glVertex3f(w2, -h2, -d2)
            glVertex3f(w2, h2, -d2)
            glVertex3f(-w2, h2, -d2)
            glEnd()

        # Сетка на полу
        if self.show_grid:
            glDisable(GL_LIGHTING)
            glLineWidth(0.8)
            glColor4f(0.2, 0.2, 0.25, 0.4)
            size = 8
            step = 1.0

            glBegin(GL_LINES)
            for i in range(-size, size + 1):
                x = i * step
                glVertex3f(x, -h2 + 0.01, -size)
                glVertex3f(x, -h2 + 0.01, size)
            for i in range(-size, size + 1):
                z = i * step
                glVertex3f(-size, -h2 + 0.01, z)
                glVertex3f(size, -h2 + 0.01, z)
            glEnd()
            glEnable(GL_LIGHTING)

        glDisable(GL_BLEND)

    def draw_axes_geometry(self):
        """Геометрия осей координат"""
        if not self.show_axes:
            return

        glDisable(GL_LIGHTING)
        glLineWidth(2.5)

        glBegin(GL_LINES)
        # Ось X (красная)
        glColor3f(1, 0.3, 0.3)
        glVertex3f(0, -self.room_size[1] / 2, 0)
        glVertex3f(3, -self.room_size[1] / 2, 0)

        # Ось Y (зеленая)
        glColor3f(0.3, 1, 0.3)
        glVertex3f(0, -self.room_size[1] / 2, 0)
        glVertex3f(0, -self.room_size[1] / 2 + 3, 0)

        # Ось Z (синяя)
        glColor3f(0.3, 0.3, 1)
        glVertex3f(0, -self.room_size[1] / 2, 0)
        glVertex3f(0, -self.room_size[1] / 2, 3)
        glEnd()

        glEnable(GL_LIGHTING)

    def resizeGL(self, w, h):
        glViewport(0, 0, w, h)
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        aspect = w / h if h > 0 else 1.0
        gluPerspective(45, aspect, 0.1, 100.0)
        glMatrixMode(GL_MODELVIEW)

    def update_physics(self):
        """Обновление физики (вызывается 60 раз в секунду)"""
        dt = 0.016  # ~60 FPS

        # Обновление источников
        for source in self.sound_sources:
            source.update(dt)

        # Обновление менеджера анимации
        self.wave_manager.update(dt)

    def paintGL(self):
        # Очистка
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()

        # Расчет FPS
        self.frame_count += 1
        if self.fps_timer.elapsed() > 1000:
            self.fps = self.frame_count * 1000 / self.fps_timer.elapsed()
            self.frame_count = 0
            self.fps_timer.restart()

        # Позиция камеры
        camera_x = self.camera_distance * math.cos(math.radians(self.camera_angle_y)) * math.cos(
            math.radians(self.camera_angle_x))
        camera_y = self.camera_distance * math.sin(math.radians(self.camera_angle_x))
        camera_z = self.camera_distance * math.sin(math.radians(self.camera_angle_y)) * math.cos(
            math.radians(self.camera_angle_x))

        # Обновление позиции света вслед за камерой
        light_x = camera_x * 0.5
        light_y = camera_y + 5
        light_z = camera_z * 0.5
        glLightfv(GL_LIGHT0, GL_POSITION, [light_x, light_y, light_z, 1])

        # Установка камеры
        gluLookAt(camera_x, camera_y, camera_z,  # Позиция камеры
                  0, 0, 0,  # Точка наведения
                  0, 1, 0)  # Вектор "вверх"

        # Рисуем комнату из display list
        if self.room_display_list:
            glCallList(self.room_display_list)

        # Рисуем оси координат
        if self.axes_display_list and self.show_axes:
            glCallList(self.axes_display_list)

        # Рисуем источники звука и их волновые фронты
        for source in self.sound_sources:
            source.draw()

        # Рисуем эффекты взаимодействия
        self.wave_manager.draw_interaction_effects(self.sound_sources)

        # Обновление заголовка окна с FPS
        if self.parent():
            self.parent().setWindowTitle(f"3D Анимация звуковых волн - FPS: {self.fps:.1f}")

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.last_mouse_pos = event.position()
        elif event.button() == Qt.RightButton:
            # Сброс камеры
            self.camera_angle_x = 30
            self.camera_angle_y = -45
            self.camera_distance = 18

    def mouseMoveEvent(self, event):
        if self.last_mouse_pos and event.buttons() & Qt.LeftButton:
            dx = event.position().x() - self.last_mouse_pos.x()
            dy = event.position().y() - self.last_mouse_pos.y()

            self.camera_angle_y += dx * 0.5
            self.camera_angle_x += dy * 0.5
            self.camera_angle_x = max(-90, min(90, self.camera_angle_x))

            self.last_mouse_pos = event.position()

    def wheelEvent(self, event):
        delta = event.angleDelta().y() / 120
        self.camera_distance = max(8, min(30, self.camera_distance - delta))


class WaveControlPanel(QWidget):
    """Панель управления анимацией волн"""

    def __init__(self, gl_widget):
        super().__init__()
        self.gl_widget = gl_widget
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # Группа управления анимацией
        animation_group = QGroupBox("Анимация волн")
        animation_layout = QVBoxLayout()

        # Скорость анимации
        speed_layout = QHBoxLayout()
        speed_layout.addWidget(QLabel("Скорость:"))
        self.speed_slider = QSlider(Qt.Horizontal)
        self.speed_slider.setRange(10, 300)
        self.speed_slider.setValue(100)
        self.speed_slider.valueChanged.connect(self.update_animation_speed)
        speed_layout.addWidget(self.speed_slider)
        animation_layout.addLayout(speed_layout)

        # Прозрачность волн
        opacity_layout = QHBoxLayout()
        opacity_layout.addWidget(QLabel("Прозрачность:"))
        self.opacity_slider = QSlider(Qt.Horizontal)
        self.opacity_slider.setRange(10, 100)
        self.opacity_slider.setValue(70)
        self.opacity_slider.valueChanged.connect(self.update_wave_opacity)
        opacity_layout.addWidget(self.opacity_slider)
        animation_layout.addLayout(opacity_layout)

        animation_group.setLayout(animation_layout)
        layout.addWidget(animation_group)

        # Группа управления источниками
        sources_group = QGroupBox("Источники звука")
        sources_layout = QVBoxLayout()

        self.source_combo = QComboBox()
        self.source_combo.addItems(["Источник 1", "Источник 2", "Источник 3"])
        self.source_combo.currentIndexChanged.connect(self.update_source_controls)
        sources_layout.addWidget(QLabel("Выберите источник:"))
        sources_layout.addWidget(self.source_combo)

        # Частота источника
        freq_layout = QHBoxLayout()
        freq_layout.addWidget(QLabel("Частота (Гц):"))
        self.frequency_spin = QDoubleSpinBox()
        self.frequency_spin.setRange(100, 1000)
        self.frequency_spin.setValue(440)
        self.frequency_spin.setSingleStep(10)
        self.frequency_spin.valueChanged.connect(self.update_frequency)
        freq_layout.addWidget(self.frequency_spin)
        sources_layout.addLayout(freq_layout)

        # Количество волн
        waves_layout = QHBoxLayout()
        waves_layout.addWidget(QLabel("Кол-во волн:"))
        self.waves_spin = QSpinBox()
        self.waves_spin.setRange(3, 20)
        self.waves_spin.setValue(8)
        self.waves_spin.valueChanged.connect(self.update_max_waves)
        waves_layout.addWidget(self.waves_spin)
        sources_layout.addLayout(waves_layout)

        # Активность
        self.active_checkbox = QCheckBox("Активен")
        self.active_checkbox.setChecked(True)
        self.active_checkbox.stateChanged.connect(self.toggle_source_active)
        sources_layout.addWidget(self.active_checkbox)

        # Волны
        self.waves_checkbox = QCheckBox("Показать волны")
        self.waves_checkbox.setChecked(True)
        self.waves_checkbox.stateChanged.connect(self.toggle_waves_visible)
        sources_layout.addWidget(self.waves_checkbox)

        sources_group.setLayout(sources_layout)
        layout.addWidget(sources_group)

        # Группа музыкальных аккордов
        chords_group = QGroupBox("Музыкальные аккорды")
        chords_layout = QVBoxLayout()

        chord_buttons_layout = QHBoxLayout()
        self.btn_major = QPushButton("Мажор (до-ми-соль)")
        self.btn_major.clicked.connect(self.set_major_chord)
        chord_buttons_layout.addWidget(self.btn_major)

        self.btn_minor = QPushButton("Минор (до-ми♭-соль)")
        self.btn_minor.clicked.connect(self.set_minor_chord)
        chord_buttons_layout.addWidget(self.btn_minor)

        chords_layout.addLayout(chord_buttons_layout)

        # Кнопки для отдельных нот
        notes_layout = QHBoxLayout()
        self.btn_note_c = QPushButton("До (261.6 Гц)")
        self.btn_note_c.clicked.connect(lambda: self.set_note(261.63))
        notes_layout.addWidget(self.btn_note_c)

        self.btn_note_g = QPushButton("Соль (392 Гц)")
        self.btn_note_g.clicked.connect(lambda: self.set_note(392.00))
        notes_layout.addWidget(self.btn_note_g)

        chords_layout.addLayout(notes_layout)

        chords_group.setLayout(chords_layout)
        layout.addWidget(chords_group)

        # Группа управления сценой
        scene_group = QGroupBox("Сцена")
        scene_layout = QVBoxLayout()

        self.grid_checkbox = QCheckBox("Показать сетку")
        self.grid_checkbox.setChecked(True)
        self.grid_checkbox.stateChanged.connect(self.toggle_grid)
        scene_layout.addWidget(self.grid_checkbox)

        self.axes_checkbox = QCheckBox("Показать оси")
        self.axes_checkbox.setChecked(True)
        self.axes_checkbox.stateChanged.connect(self.toggle_axes)
        scene_layout.addWidget(self.axes_checkbox)

        self.walls_checkbox = QCheckBox("Показать стены")
        self.walls_checkbox.setChecked(True)
        self.walls_checkbox.stateChanged.connect(self.toggle_walls)
        scene_layout.addWidget(self.walls_checkbox)

        scene_layout.addWidget(QLabel("Управление камерой:"))
        scene_layout.addWidget(QLabel("• ЛКМ - вращение"))
        scene_layout.addWidget(QLabel("• Колесико - масштаб"))
        scene_layout.addWidget(QLabel("• ПКМ - сброс камеры"))

        scene_group.setLayout(scene_layout)
        layout.addWidget(scene_group)

        # Информация
        info_group = QGroupBox("Информация")
        info_layout = QVBoxLayout()

        self.info_label = QLabel(
            "Анимированные звуковые волны:\n"
            "• Круги - волновые фронты\n"
            "• Расширяются со скоростью звука\n"
            "• Цвет соответствует источнику\n"
            "• Частота определяет скорость\n"
            "• Амплитуда - толщина линий\n\n"
            "FPS: 60"
        )
        self.info_label.setWordWrap(True)
        info_layout.addWidget(self.info_label)

        info_group.setLayout(info_layout)
        layout.addWidget(info_group)

        layout.addStretch()
        self.setLayout(layout)

        # Инициализация значений
        self.update_source_controls(0)

    def update_animation_speed(self, value):
        """Обновление скорости анимации"""
        speed_factor = value / 100.0
        for source in self.gl_widget.sound_sources:
            source.wave_speed_factor = speed_factor

    def update_wave_opacity(self, value):
        """Обновление прозрачности волн"""
        opacity = value / 100.0
        for source in self.gl_widget.sound_sources:
            source.wave_opacity = opacity

    def update_source_controls(self, index):
        if 0 <= index < len(self.gl_widget.sound_sources):
            source = self.gl_widget.sound_sources[index]
            self.frequency_spin.setValue(source.frequency)
            self.waves_spin.setValue(source.max_waves)
            self.active_checkbox.setChecked(source.is_active)
            self.waves_checkbox.setChecked(source.show_waves)

    def update_frequency(self, value):
        idx = self.source_combo.currentIndex()
        if 0 <= idx < len(self.gl_widget.sound_sources):
            source = self.gl_widget.sound_sources[idx]
            source.frequency = value
            source.wavelength = source.wave_speed / value
            source.wave_number = 2 * math.pi / source.wavelength

    def update_max_waves(self, value):
        idx = self.source_combo.currentIndex()
        if 0 <= idx < len(self.gl_widget.sound_sources):
            self.gl_widget.sound_sources[idx].max_waves = value

    def toggle_source_active(self, state):
        idx = self.source_combo.currentIndex()
        if 0 <= idx < len(self.gl_widget.sound_sources):
            self.gl_widget.sound_sources[idx].is_active = (state == Qt.Checked)

    def toggle_waves_visible(self, state):
        idx = self.source_combo.currentIndex()
        if 0 <= idx < len(self.gl_widget.sound_sources):
            self.gl_widget.sound_sources[idx].show_waves = (state == Qt.Checked)

    def set_major_chord(self):
        """Установить мажорный аккорд"""
        frequencies = [261.63, 329.63, 392.00]  # До, Ми, Соль
        for i, freq in enumerate(frequencies):
            if i < len(self.gl_widget.sound_sources):
                source = self.gl_widget.sound_sources[i]
                source.frequency = freq
                source.wavelength = source.wave_speed / freq
                source.wave_number = 2 * math.pi / source.wavelength
                source.is_active = True

        self.update_source_controls(self.source_combo.currentIndex())

    def set_minor_chord(self):
        """Установить минорный аккорд"""
        frequencies = [261.63, 311.13, 392.00]  # До, Ми♭, Соль
        for i, freq in enumerate(frequencies):
            if i < len(self.gl_widget.sound_sources):
                source = self.gl_widget.sound_sources[i]
                source.frequency = freq
                source.wavelength = source.wave_speed / freq
                source.wave_number = 2 * math.pi / source.wavelength
                source.is_active = True

        self.update_source_controls(self.source_combo.currentIndex())

    def set_note(self, frequency):
        """Установить ноту на выбранном источнике"""
        idx = self.source_combo.currentIndex()
        if 0 <= idx < len(self.gl_widget.sound_sources):
            source = self.gl_widget.sound_sources[idx]
            source.frequency = frequency
            source.wavelength = source.wave_speed / frequency
            source.wave_number = 2 * math.pi / source.wavelength
            self.frequency_spin.setValue(frequency)

    def toggle_grid(self, state):
        self.gl_widget.show_grid = (state == Qt.Checked)

    def toggle_axes(self, state):
        self.gl_widget.show_axes = (state == Qt.Checked)

    def toggle_walls(self, state):
        self.gl_widget.show_walls = (state == Qt.Checked)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("3D Анимация звуковых волн")
        self.setGeometry(100, 100, 1400, 800)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout()
        central_widget.setLayout(main_layout)

        # 3D виджет
        self.gl_widget = Room3DWidget()
        main_layout.addWidget(self.gl_widget, 4)  # 80% ширины

        # Панель управления
        self.control_panel = WaveControlPanel(self.gl_widget)
        main_layout.addWidget(self.control_panel, 1)  # 20% ширины

        # Статус бар
        self.statusBar().showMessage("Готово. ЛКМ - вращение, колесико - масштаб, ПКМ - сброс камеры")


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == '__main__':
    main()