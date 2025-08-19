import obspython as S
import time
import webbrowser

class Hotkey:
    def __init__(self, callback, obs_settings, _id):
        self.obs_settings = obs_settings
        self.hotkey_id = S.OBS_INVALID_HOTKEY_ID
        self.hotkey_saved_key = None
        self.callback = callback
        self._id = _id
        self.load()

    def load(self):
        self.hotkey_saved_key = S.obs_data_get_array(self.obs_settings, str(self._id))
        S.obs_data_array_release(self.hotkey_saved_key)
        self.hotkey_id = S.obs_hotkey_register_frontend(str(self._id), str(self._id), self.callback)
        S.obs_hotkey_load(self.hotkey_id, self.hotkey_saved_key)
        self.save()

    def save(self):
        self.hotkey_saved_key = S.obs_hotkey_save(self.hotkey_id)
        S.obs_data_set_array(self.obs_settings, str(self._id), self.hotkey_saved_key)
        S.obs_data_array_release(self.hotkey_saved_key)

# --- Push to Hide mode ---
def mapkey_callback(pressed):
    obs_source = S.obs_frontend_get_current_scene()
    if data.scene != "" and data.scene != S.obs_source_get_name(obs_source):
        S.obs_source_release(obs_source)
        return
    S.obs_source_release(obs_source)

    if pressed:
        time.sleep(data.show_delay)
        toggle(True)
    else:
        time.sleep(data.hide_delay)
        toggle(False)

# --- Toggle mode ---
def togglekey_callback(pressed, hotkey_id=None):
    if not pressed:
        return

    obs_source = S.obs_frontend_get_current_scene()
    if data.scene != "" and data.scene != S.obs_source_get_name(obs_source):
        S.obs_source_release(obs_source)
        return

    current_scene = S.obs_scene_from_source(obs_source)
    scene_item = S.obs_scene_find_source(current_scene, data.image)
    visible = S.obs_sceneitem_visible(scene_item)

    if not visible:
        # enable with any hotkey
        time.sleep(data.show_delay)
        S.obs_sceneitem_set_visible(scene_item, True)
        data.last_toggle_key = hotkey_id
    else:
        # disable only if the same key is pressed again
        if data.last_toggle_key == hotkey_id:
            time.sleep(data.hide_delay)
            S.obs_sceneitem_set_visible(scene_item, False)
            data.last_toggle_key = None
        else:
            # if another key is pressed → keep enabled, but change active hotkey
            data.last_toggle_key = hotkey_id

    S.obs_source_release(obs_source)

def toggle(boolean):
    obs_source = S.obs_frontend_get_current_scene()
    current_scene = S.obs_scene_from_source(obs_source)
    scene_item = S.obs_scene_find_source(current_scene, data.image)
    S.obs_sceneitem_set_visible(scene_item, boolean)
    S.obs_source_release(obs_source)

def script_description():
    return (
        "Описание (RU):\n"
        "Скрипт добавляет хоткеи для скрытия/показа карты в игре Squad.\n\n"
        "Режимы:\n"
        "- Push to Hide: картинка показывается пока держите кнопку.\n"
        "- Toggle: картинка включается/выключается по нажатию. Логика: любое нажатие включает, выключение происходит только повторным нажатием той же кнопки.\n\n"
        "Необходимо добавить следующие хоткеи: Shift + M, Shift + Capslock, M, Capslock.\n"
        "Рекомендуется также добавить случайную (резервную) клавишу, чтобы в случае сбоя можно было сбросить картинку.\n"
        "Рекомендуемое значение для hide delay: 0.20 сек.\n\n"
        "Автор изначального скрипта для игры Rust - knaxel\n"
        "Переделал скрипт для игры Squad - Regge\n\n"
        "Description (EN):\n"
        "This script adds hotkeys to hide/show the map in Squad.\n\n"
        "Modes:\n"
        "- Push to Hide: the image is shown while holding the button.\n"
        "- Toggle: the image toggles on/off when pressed. Logic: any press enables, disabling only happens by pressing the same key again.\n\n"
        "You must add the following hotkeys: Shift + M, Shift + Capslock, M, Capslock.\n"
        "It is also recommended to add a random (backup) key to reset the image if something breaks.\n"
        "Recommended value for hide delay: 0.20 sec.\n\n"
        "Original script for Rust - knaxel\n"
        "Modified for Squad - Regge"
    )

# --- buttons for links ---
def open_github(props, prop):
    webbrowser.open("https://github.com/knaxel")

def open_youtube(props, prop):
    webbrowser.open("https://www.youtube.com/@Regge1337")

def open_telegram(props, prop):
    webbrowser.open("https://t.me/reggeyt")

def script_properties():
    properties = S.obs_properties_create()
    S.obs_properties_add_text(properties, "squad_map_source_name", "squad_map_source_name:", S.OBS_TEXT_DEFAULT)
    S.obs_properties_add_text(properties, "squad_scene_name", "squad_scene_name:", S.OBS_TEXT_DEFAULT)
    S.obs_properties_add_float_slider(properties, "squad_map_show_delay", "show delay (сек):", 0, 5, .1)
    S.obs_properties_add_float_slider(properties, "squad_map_hide_delay", "hide delay (сек):", 0, 5, .1)

    # group for authorship
    group = S.obs_properties_create()
    S.obs_properties_add_button(group, "github_link", "Открыть GitHub (knaxel)", open_github)
    S.obs_properties_add_button(group, "youtube_link", "Открыть YouTube (Regge)", open_youtube)
    S.obs_properties_add_button(group, "telegram_link", "Написать в Telegram (Regge)", open_telegram)
    S.obs_properties_add_group(properties, "author_group", "Авторство и помощь / Authorship & Support", S.OBS_GROUP_NORMAL, group)

    return properties

def script_update(settings):
    data.image = S.obs_data_get_string(settings, "squad_map_source_name")
    data.scene = S.obs_data_get_string(settings, "squad_scene_name")
    data.show_delay = S.obs_data_get_double(settings, "squad_map_show_delay")
    data.hide_delay = S.obs_data_get_double(settings, "squad_map_hide_delay")

def script_load(settings):
    # register with hotkey_id passing
    def toggle_wrapper(pressed):
        togglekey_callback(pressed, data.hotkey_toggle.hotkey_id)

    data.hotkey_push = Hotkey(mapkey_callback, settings, "SquadMap Push to Hide")
    data.hotkey_toggle = Hotkey(toggle_wrapper, settings, "SquadMap Toggle")
    data.image = S.obs_data_get_string(settings, "squad_map_source_name")
    data.scene = S.obs_data_get_string(settings, "squad_scene_name")
    data.show_delay = S.obs_data_get_double(settings, "squad_map_show_delay")
    data.hide_delay = S.obs_data_get_double(settings, "squad_map_hide_delay")
    data.last_toggle_key = None

def script_save(settings):
    data.hotkey_push.save()
    data.hotkey_toggle.save()

class Data:
    image = ""
    scene = ""
    show_delay = 0.0
    hide_delay = 0.0
    hotkey_push = None
    hotkey_toggle = None
    last_toggle_key = None

data = Data()
