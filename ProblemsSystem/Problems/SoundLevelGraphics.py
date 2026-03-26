import sys
import numpy as np
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                               QHBoxLayout, QPushButton, QSlider, QLabel,
                               QGroupBox, QSpinBox, QCheckBox, QComboBox, QDoubleSpinBox)
from PySide6.QtOpenGLWidgets import QOpenGLWidget
from PySide6.QtCore import Qt, QTimer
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
        self.wave_number = 2 * np.pi / self.wavelength
        self.show_waves = True
        self.show_interference = True
        self.is_active = True

    def update(self, dt):
        """Обновление фазы волны"""
        self.phase += 2 * np.pi * self.frequency * dt

    def get_wave_value(self, point, time):
        """Вычисление значения волны в точке в данный момент времени"""
        if not self.is_active:
            return 0.0

        r = np.linalg.norm(point - self.position)
        if r < 0.01:
            return 0.0

        # Сферическая волна
        value = (self.amplitude / r) * math.cos(self.wave_number * r - self.phase + time)
        return value

    def draw(self):
        """Отрисовка источника"""
        if not self.is_active:
            return

        glPushMatrix()
        glTranslatef(*self.position)

        # Рисуем источник звука (сфера)
        glColor3f(*self.color)
        glPushMatrix()
        glScalef(0.08, 0.08, 0.08)
        self._draw_sphere()
        glPopMatrix()

        glPopMatrix()

    def _draw_sphere(self):
        """Рисуем сферу для источника"""
        quadric = gluNewQuadric()
        gluSphere(quadric, 1.0, 12, 12)
        gluDeleteQuadric(quadric)


class WaveInterferenceVisualizer:
    """Визуализатор интерференции волн"""

    def __init__(self, room_size, resolution=50):
        self.room_size = room_size
        self.resolution = resolution
        self.wave_plane_height = 0.2  # Высота плоскости визуализации
        self.show_interference = True
        self.show_wave_fronts = True
        self.show_intensity_map = True
        self.intensity_scale = 2.0
        self.time = 0.0

        # Создаем сетку для визуализации
        self.create_grid()

    def create_grid(self):
        """Создание сетки точек для расчета интерференции"""
        w, h, d = self.room_size
        x = np.linspace(-w / 2, w / 2, self.resolution)
        z = np.linspace(-d / 2, d / 2, self.resolution)
        self.X, self.Z = np.meshgrid(x, z)
        self.Y = np.full_like(self.X, self.wave_plane_height)

    def calculate_interference(self, sources, point, time):
        """Расчет суммарной интерференции в точке"""
        if not self.show_interference:
            return 0.0

        total_wave = 0.0
        for source in sources:
            if source.is_active:
                total_wave += source.get_wave_value(point, time)

        return total_wave

    def calculate_intensity(self, sources, point, time):
        """Расчет интенсивности звука в точке"""
        if not self.show_intensity_map:
            return 0.0

        # Вычисляем волновое поле
        total_wave = self.calculate_interference(sources, point, time)

        # Интенсивность пропорциональна квадрату амплитуды
        intensity = total_wave ** 2

        return min(intensity * self.intensity_scale, 1.0)

    def draw(self, sources):
        """Отрисовка интерференционной картины"""
        if not any(source.is_active for source in sources):
            return

        self.time += 0.1

        # Рисуем интерференционную карту на полу
        if self.show_intensity_map:
            self._draw_intensity_map(sources)

        # Рисуем волновые фронты
        if self.show_wave_fronts:
            self._draw_wave_fronts(sources)

        # Рисуем линии конструктивной/деструктивной интерференции
        if len(sources) >= 2:
            self._draw_interference_lines(sources)

    def _draw_intensity_map(self, sources):
        """Рисуем карту интенсивности на плоскости"""
        glPushMatrix()
        glTranslatef(0, self.wave_plane_height, 0)

        # Используем более простой подход с QUADS
        glBegin(GL_QUADS)

        for i in range(self.resolution - 1):
            for j in range(self.resolution - 1):
                # Четыре точки квада
                points = [
                    np.array([self.X[i, j], self.wave_plane_height, self.Z[i, j]]),
                    np.array([self.X[i + 1, j], self.wave_plane_height, self.Z[i + 1, j]]),
                    np.array([self.X[i + 1, j + 1], self.wave_plane_height, self.Z[i + 1, j + 1]]),
                    np.array([self.X[i, j + 1], self.wave_plane_height, self.Z[i, j + 1]])
                ]

                # Вычисляем интенсивность в центре квада
                center = sum(points) / 4
                intensity = self.calculate_intensity(sources, center, self.time)

                # Цвет от синего (низкая интенсивность) к красному (высокая)
                r = intensity
                g = max(0, 0.5 - intensity * 0.5)
                b = max(0, 1.0 - intensity)

                glColor4f(r, g, b, 0.6)

                for point in points:
                    glVertex3f(point[0], 0, point[2])

        glEnd()
        glPopMatrix()

    def _draw_wave_fronts(self, sources):
        """Рисуем волновые фронты от активных источников"""
        glPushMatrix()
        glTranslatef(0, self.wave_plane_height + 0.01, 0)

        for source in sources:
            if not source.is_active:
                continue

            # Рисуем несколько круговых волновых фронтов
            num_circles = 5
            for i in range(1, num_circles + 1):
                radius = i * source.wavelength

                # Прозрачность уменьшается с расстоянием
                alpha = max(0, 0.6 - i * 0.1)
                glColor4f(*source.color, alpha)
                glLineWidth(1.5)

                glBegin(GL_LINE_STRIP)
                for angle in np.linspace(0, 2 * np.pi, 100):
                    x = source.position[0] + radius * math.cos(angle)
                    z = source.position[2] + radius * math.sin(angle)
                    glVertex3f(x, 0, z)
                glEnd()

        glPopMatrix()

    def _draw_interference_lines(self, sources):
        """Рисуем линии конструктивной и деструктивной интерференции"""
        if len(sources) < 2:
            return

        glPushMatrix()
        glTranslatef(0, self.wave_plane_height + 0.02, 0)

        # Для каждой пары источников
        for i in range(len(sources)):
            for j in range(i + 1, len(sources)):
                if not sources[i].is_active or not sources[j].is_active:
                    continue

                s1 = sources[i]
                s2 = sources[j]

                # Разность фаз
                phase_diff = s1.phase - s2.phase

                # Рисуем гиперболы конструктивной интерференции
                glColor4f(1, 1, 0, 0.8)  # Желтый - конструктивная
                glLineWidth(2.0)
                self._draw_interference_hyperbolas(s1.position, s2.position,
                                                   s1.wavelength, phase_diff,
                                                   constructive=True)

                # Рисуем гиперболы деструктивной интерференции
                glColor4f(0.5, 0.5, 1, 0.6)  # Синий - деструктивная
                glLineWidth(1.0)
                self._draw_interference_hyperbolas(s1.position, s2.position,
                                                   s1.wavelength, phase_diff,
                                                   constructive=False)

        glPopMatrix()

    def _draw_interference_hyperbolas(self, pos1, pos2, wavelength, phase_diff, constructive=True):
        """Рисуем гиперболы интерференции между двумя источниками"""
        d = np.linalg.norm(pos1 - pos2)  # Расстояние между источниками

        if d == 0:
            return

        # Разность хода для конструктивной/деструктивной интерференции
        if constructive:
            delta_multiplier = 0  # m * wavelength
        else:
            delta_multiplier = 0.5  # (m + 0.5) * wavelength

        # Рисуем несколько линий интерференции
        for m in range(-3, 4):  # Уменьшил диапазон для лучшей производительности
            delta = (m + delta_multiplier) * wavelength - phase_diff * wavelength / (2 * np.pi)

            # Параметрическое уравнение гиперболы
            a = abs(delta) / 2
            if a > d / 2:  # Нефизичный случай
                continue

            c = d / 2
            b = math.sqrt(c ** 2 - a ** 2) if c ** 2 > a ** 2 else 0.1

            center = (pos1 + pos2) / 2
            dx = pos2[0] - pos1[0]
            dz = pos2[2] - pos1[2]
            angle = math.atan2(dz, dx)

            # Рисуем две ветви гиперболы
            for sign in [-1, 1]:
                glBegin(GL_LINE_STRIP)
                for t in np.linspace(-2, 2, 80):  # Уменьшил количество точек
                    x = a * math.cosh(t)
                    z = b * math.sinh(t) * sign

                    # Поворот и смещение
                    x_rot = center[0] + x * math.cos(angle) - z * math.sin(angle)
                    z_rot = center[2] + x * math.sin(angle) + z * math.cos(angle)

                    # Проверка на выход за пределы комнаты
                    w, _, d_room = self.room_size
                    if abs(x_rot) < w / 2 and abs(z_rot) < d_room / 2:
                        glVertex3f(x_rot, 0, z_rot)
                glEnd()


class Room3DWidget(QOpenGLWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.room_size = [6.0, 3.0, 6.0]  # Ширина, высота, глубина
        self.camera_angle_x = 30
        self.camera_angle_y = -45
        self.camera_distance = 15
        self.last_mouse_pos = None

        # Инициализируем источники звука с разными частотами
        self.sound_sources = [
            SoundSource(-1.5, 1, -1.5, color=(1, 0, 0), frequency=440),  # Ля первой октавы
            SoundSource(1.5, 1, 1.5, color=(0, 1, 0), frequency=493.88),  # Си
        ]

        # Инициализируем визуализатор интерференции
        self.wave_viz = WaveInterferenceVisualizer(self.room_size, resolution=60)  # Уменьшил разрешение

        # Настройка таймера для анимации
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.animate)
        self.timer.start(50)  # 20 FPS

        # Время для анимации
        self.animation_time = 0
        self.dt = 0.05

        # Включить обработку жестов мыши
        self.setFocusPolicy(Qt.StrongFocus)

    def initializeGL(self):
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glClearColor(0.08, 0.08, 0.12, 1.0)  # Темно-синий фон

    def resizeGL(self, w, h):
        glViewport(0, 0, w, h)
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        aspect = w / h if h > 0 else 1.0
        gluPerspective(45, aspect, 0.1, 100.0)
        glMatrixMode(GL_MODELVIEW)

    def animate(self):
        """Анимация волн"""
        self.animation_time += self.dt
        for source in self.sound_sources:
            source.update(self.dt)
        self.update()

    def paintGL(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glLoadIdentity()

        # Позиция камеры
        camera_x = self.camera_distance * np.cos(np.radians(self.camera_angle_y)) * np.cos(
            np.radians(self.camera_angle_x))
        camera_y = self.camera_distance * np.sin(np.radians(self.camera_angle_x))
        camera_z = self.camera_distance * np.sin(np.radians(self.camera_angle_y)) * np.cos(
            np.radians(self.camera_angle_x))

        gluLookAt(camera_x, camera_y, camera_z,  # Позиция камеры
                  0, 0, 0,  # Точка наведения
                  0, 1, 0)  # Вектор "вверх"

        # Рисуем комнату
        self._draw_room()

        # Рисуем сетку пола
        self._draw_floor_grid()

        # Рисуем интерференционную картину
        self.wave_viz.draw(self.sound_sources)

        # Рисуем все источники звука
        for source in self.sound_sources:
            source.draw()

    def _draw_room(self):
        """Рисуем стены комнаты"""
        w, h, d = self.room_size
        w /= 2
        h /= 2
        d /= 2

        glEnable(GL_BLEND)

        # Пол
        glBegin(GL_QUADS)
        glColor4f(0.15, 0.15, 0.2, 0.9)
        glVertex3f(-w, -h, -d)
        glVertex3f(-w, -h, d)
        glVertex3f(w, -h, d)
        glVertex3f(w, -h, -d)
        glEnd()

        # Задняя стена
        glBegin(GL_QUADS)
        glColor4f(0.1, 0.1, 0.15, 0.3)
        glVertex3f(-w, -h, -d)
        glVertex3f(w, -h, -d)
        glVertex3f(w, h, -d)
        glVertex3f(-w, h, -d)
        glEnd()

        glDisable(GL_BLEND)

        # Каркас комнаты
        glLineWidth(1.5)
        glColor3f(0.4, 0.4, 0.5)
        glBegin(GL_LINES)

        # Вертикальные линии
        glVertex3f(-w, -h, -d)
        glVertex3f(-w, h, -d)
        glVertex3f(w, -h, -d)
        glVertex3f(w, h, -d)
        glVertex3f(-w, -h, d)
        glVertex3f(-w, h, d)
        glVertex3f(w, -h, d)
        glVertex3f(w, h, d)

        # Верхние линии
        glVertex3f(-w, h, -d)
        glVertex3f(w, h, -d)
        glVertex3f(-w, h, d)
        glVertex3f(w, h, d)
        glVertex3f(-w, h, -d)
        glVertex3f(-w, h, d)
        glVertex3f(w, h, -d)
        glVertex3f(w, h, d)

        glEnd()

    def _draw_floor_grid(self):
        """Рисуем сетку на полу"""
        glLineWidth(0.5)
        glColor4f(0.3, 0.3, 0.4, 0.3)
        size = int(max(self.room_size[0], self.room_size[2]) / 2)
        step = 0.5

        glBegin(GL_LINES)

        # Линии по X
        for i in range(-size * 2, size * 2 + 1):
            x = i * step
            glVertex3f(x, -self.room_size[1] / 2 + 0.001, -size)
            glVertex3f(x, -self.room_size[1] / 2 + 0.001, size)

        # Линии по Z
        for i in range(-size * 2, size * 2 + 1):
            z = i * step
            glVertex3f(-size, -self.room_size[1] / 2 + 0.001, z)
            glVertex3f(size, -self.room_size[1] / 2 + 0.001, z)

        glEnd()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.last_mouse_pos = event.position()

    def mouseMoveEvent(self, event):
        if self.last_mouse_pos and event.buttons() & Qt.LeftButton:
            dx = event.position().x() - self.last_mouse_pos.x()
            dy = event.position().y() - self.last_mouse_pos.y()

            self.camera_angle_y += dx * 0.5
            self.camera_angle_x += dy * 0.5
            self.camera_angle_x = max(-90, min(90, self.camera_angle_x))

            self.last_mouse_pos = event.position()
            self.update()

    def wheelEvent(self, event):
        delta = event.angleDelta().y() / 120
        self.camera_distance = max(5, min(30, self.camera_distance - delta))
        self.update()


class InterferenceControlPanel(QWidget):
    """Панель управления интерференцией"""

    def __init__(self, gl_widget):
        super().__init__()
        self.gl_widget = gl_widget
        self.wave_viz = gl_widget.wave_viz
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # Группа управления интерференцией
        interference_group = QGroupBox("Интерференция волн")
        interference_layout = QVBoxLayout()

        # Включение/выключение визуализации
        self.intensity_checkbox = QCheckBox("Карта интенсивности")
        self.intensity_checkbox.setChecked(True)
        self.intensity_checkbox.stateChanged.connect(self.toggle_intensity_map)
        interference_layout.addWidget(self.intensity_checkbox)

        self.waves_checkbox = QCheckBox("Волновые фронты")
        self.waves_checkbox.setChecked(True)
        self.waves_checkbox.stateChanged.connect(self.toggle_wave_fronts)
        interference_layout.addWidget(self.waves_checkbox)

        self.lines_checkbox = QCheckBox("Линии интерференции")
        self.lines_checkbox.setChecked(True)
        self.lines_checkbox.stateChanged.connect(self.toggle_interference_lines)
        interference_layout.addWidget(self.lines_checkbox)

        # Управление масштабом
        intensity_layout = QHBoxLayout()
        intensity_layout.addWidget(QLabel("Масштаб:"))
        self.intensity_scale = QDoubleSpinBox()
        self.intensity_scale.setRange(0.1, 10.0)
        self.intensity_scale.setValue(2.0)
        self.intensity_scale.setSingleStep(0.1)
        self.intensity_scale.valueChanged.connect(self.update_intensity_scale)
        intensity_layout.addWidget(self.intensity_scale)
        interference_layout.addLayout(intensity_layout)

        # Высота плоскости визуализации
        height_layout = QHBoxLayout()
        height_layout.addWidget(QLabel("Высота:"))
        self.wave_height = QDoubleSpinBox()
        self.wave_height.setRange(-1.0, 2.0)
        self.wave_height.setValue(0.2)
        self.wave_height.setSingleStep(0.1)
        self.wave_height.valueChanged.connect(self.update_wave_height)
        height_layout.addWidget(self.wave_height)
        interference_layout.addLayout(height_layout)

        interference_group.setLayout(interference_layout)
        layout.addWidget(interference_group)

        # Группа управления источниками
        sources_group = QGroupBox("Управление источниками")
        sources_layout = QVBoxLayout()

        self.source_combo = QComboBox()
        self.source_combo.addItems(["Источник 1", "Источник 2"])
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

        # Амплитуда
        amp_layout = QHBoxLayout()
        amp_layout.addWidget(QLabel("Амплитуда:"))
        self.amplitude_slider = QSlider(Qt.Horizontal)
        self.amplitude_slider.setRange(1, 100)
        self.amplitude_slider.setValue(50)
        self.amplitude_slider.valueChanged.connect(self.update_amplitude)
        amp_layout.addWidget(self.amplitude_slider)
        sources_layout.addLayout(amp_layout)

        # Активность
        self.active_checkbox = QCheckBox("Активен")
        self.active_checkbox.setChecked(True)
        self.active_checkbox.stateChanged.connect(self.toggle_source_active)
        sources_layout.addWidget(self.active_checkbox)

        # Кнопки для частот
        freq_buttons_layout = QHBoxLayout()
        self.btn_freq_low = QPushButton("440 Гц (Ля)")
        self.btn_freq_low.clicked.connect(lambda: self.set_frequency(440))
        freq_buttons_layout.addWidget(self.btn_freq_low)

        self.btn_freq_high = QPushButton("880 Гц (Ля октавой выше)")
        self.btn_freq_high.clicked.connect(lambda: self.set_frequency(880))
        freq_buttons_layout.addWidget(self.btn_freq_high)

        sources_layout.addLayout(freq_buttons_layout)

        sources_group.setLayout(sources_layout)
        layout.addWidget(sources_group)

        # Группа симуляции
        sim_group = QGroupBox("Симуляция")
        sim_layout = QVBoxLayout()

        self.btn_reset = QPushButton("Сбросить фазы")
        self.btn_reset.clicked.connect(self.reset_simulation)
        sim_layout.addWidget(self.btn_reset)

        self.btn_pause = QPushButton("Пауза/Продолжить")
        self.btn_pause.clicked.connect(self.toggle_pause)
        sim_layout.addWidget(self.btn_pause)

        sim_group.setLayout(sim_layout)
        layout.addWidget(sim_group)

        # Информация об интерференции
        info_group = QGroupBox("Информация")
        info_layout = QVBoxLayout()

        self.info_label = QLabel(
            "Конструктивная интерференция (яркие области):\n"
            "• Усиление звука\n"
            "• Волны в фазе\n\n"
            "Деструктивная интерференция (темные линии):\n"
            "• Ослабление звука\n"
            "• Волны в противофазе\n\n"
            "ЛКМ - вращение камеры\n"
            "Колесико - масштаб"
        )
        self.info_label.setWordWrap(True)
        info_layout.addWidget(self.info_label)

        info_group.setLayout(info_layout)
        layout.addWidget(info_group)

        layout.addStretch()
        self.setLayout(layout)

        # Инициализация значений
        self.update_source_controls(0)

    def toggle_intensity_map(self, state):
        self.wave_viz.show_intensity_map = (state == Qt.Checked)

    def toggle_wave_fronts(self, state):
        self.wave_viz.show_wave_fronts = (state == Qt.Checked)

    def toggle_interference_lines(self, state):
        self.wave_viz.show_interference = (state == Qt.Checked)

    def update_intensity_scale(self, value):
        self.wave_viz.intensity_scale = value

    def update_wave_height(self, value):
        self.wave_viz.wave_plane_height = value
        self.wave_viz.create_grid()

    def update_source_controls(self, index):
        if 0 <= index < len(self.gl_widget.sound_sources):
            source = self.gl_widget.sound_sources[index]
            self.frequency_spin.setValue(source.frequency)
            self.amplitude_slider.setValue(int(source.amplitude * 50))
            self.active_checkbox.setChecked(source.is_active)

    def update_frequency(self, value):
        idx = self.source_combo.currentIndex()
        if 0 <= idx < len(self.gl_widget.sound_sources):
            source = self.gl_widget.sound_sources[idx]
            source.frequency = value
            source.wavelength = source.wave_speed / value
            source.wave_number = 2 * np.pi / source.wavelength

    def update_amplitude(self, value):
        idx = self.source_combo.currentIndex()
        if 0 <= idx < len(self.gl_widget.sound_sources):
            self.gl_widget.sound_sources[idx].amplitude = value / 50.0

    def toggle_source_active(self, state):
        idx = self.source_combo.currentIndex()
        if 0 <= idx < len(self.gl_widget.sound_sources):
            self.gl_widget.sound_sources[idx].is_active = (state == Qt.Checked)

    def set_frequency(self, frequency):
        idx = self.source_combo.currentIndex()
        if 0 <= idx < len(self.gl_widget.sound_sources):
            source = self.gl_widget.sound_sources[idx]
            source.frequency = frequency
            source.wavelength = source.wave_speed / frequency
            source.wave_number = 2 * np.pi / source.wavelength
            self.frequency_spin.setValue(frequency)

    def reset_simulation(self):
        """Сбросить фазы источников"""
        for source in self.gl_widget.sound_sources:
            source.phase = 0

    def toggle_pause(self):
        """Пауза/продолжение анимации"""
        if self.gl_widget.timer.isActive():
            self.gl_widget.timer.stop()
            self.btn_pause.setText("Продолжить")
        else:
            self.gl_widget.timer.start(50)
            self.btn_pause.setText("Пауза")