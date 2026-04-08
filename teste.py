import cv2
import mediapipe as mp

from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.clock import Clock
from kivy.graphics.texture import Texture
from kivy.config import Config

mp_drawing = mp.solutions.drawing_utils
mp_pose = mp.solutions.pose


# ---------- MENU ----------
class MenuScreen(Screen):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        layout = BoxLayout(orientation='vertical')

        btn = Button(text="Abrir Câmara",
                     size_hint=(1,0.2))

        btn.bind(on_press=self.open_camera)

        layout.add_widget(btn)
        self.add_widget(layout)

    def open_camera(self, instance):
        self.manager.current = "camera"


# ---------- CAMERA ----------
class CameraScreen(Screen):
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        layout = BoxLayout(orientation='vertical')

        self.img = Image()
        layout.add_widget(self.img)

        back_btn = Button(text="Voltar", size_hint=(1,0.2))
        back_btn.bind(on_press=self.go_back)

        layout.add_widget(back_btn)

        self.add_widget(layout)

        self.capture = cv2.VideoCapture(0)

        self.pose = mp_pose.Pose(
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )

        Clock.schedule_interval(self.update, 1.0/30.0)

    def update(self, dt):

        ret, frame = self.capture.read()
        if not ret:
            return

        image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.pose.process(image)

        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

        if results.pose_landmarks:
            mp_drawing.draw_landmarks(
                image,
                results.pose_landmarks,
                mp_pose.POSE_CONNECTIONS
            )

        buf = cv2.flip(image, 0).tobytes()
        texture = Texture.create(size=(image.shape[1], image.shape[0]), colorfmt='bgr')
        texture.blit_buffer(buf, colorfmt='bgr', bufferfmt='ubyte')

        self.img.texture = texture

    def go_back(self, instance):
        self.manager.current = "menu"


# ---------- APP ----------
class MainApp(App):

    def build(self):

        sm = ScreenManager()

        sm.add_widget(MenuScreen(name='menu'))
        sm.add_widget(CameraScreen(name='camera'))

        return sm


MainApp().run()