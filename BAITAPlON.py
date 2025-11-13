import tkinter as tk
from tkinter import ttk
import random
import pygame
class Song:
    def __init__(self, title, artist, duration, filepath):
        self.title = title
        self.artist = artist
        self.duration = duration
        self.filepath = filepath
        self.next = None
        self.prev = None

    def __str__(self):
        return f"{self.title} - {self.artist}"

class Playlist:
    def __init__(self):
        self.head = None
        self.tail = None
        self.current_song = None
        self.is_repeat = False

    def add_song(self, title, artist, duration, filepath):
        new_song = Song(title, artist, duration, filepath)
        if not self.head:
            self.head = new_song
            self.tail = new_song
            self.current_song = new_song
        else:
            new_song.prev = self.tail
            self.tail.next = new_song
            self.tail = new_song
    def next_song(self):
        if not self.current_song: return False
        if self.current_song.next:
            self.current_song = self.current_song.next
            return True
        elif self.is_repeat:
            self.current_song = self.head
            return True
        else: return False
    def prev_song(self):
        if self.current_song and self.current_song.prev:
            self.current_song = self.current_song.prev
            return True
        return False
    def toggle_repeat(self):
        self.is_repeat = not self.is_repeat
        return self.is_repeat
    def shuffle_playlist(self):
        if not self.head or not self.head.next: return
        songs_list = []
        current = self.head
        while current:
            songs_list.append(current)
            current = current.next
        random.shuffle(songs_list)
        self.head = songs_list[0]
        self.current_song = self.head
        self.head.prev = None
        for i in range(len(songs_list) - 1):
            songs_list[i].next = songs_list[i+1]
            songs_list[i+1].prev = songs_list[i]
        self.tail = songs_list[-1]
        self.tail.next = None
class MusicPlayerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("My Music Player")
        self.root.geometry("450x350") 
        pygame.init()
        pygame.mixer.init()
        self.player_state = "stopped"
        self.my_playlist = Playlist()
        self.populate_playlist()
        self.create_widgets()
        self.load_current_song(autoplay=False)
        self.update_ui()
    def populate_playlist(self):
        self.my_playlist.add_song(
            "Em Của Ngày Hôm Qua", "Sơn Tùng MTP", 240,
            r"D:\Em Của Ngày Hôm Qua.mp3"
        )
        self.my_playlist.add_song(
            "Nơi Này Có Anh", "Sơn Tùng MTP", 250,
            r"D:\Nơi Này Có Anh.mp3"
        )
        self.my_playlist.add_song(
            "Waiting For You", "MONO", 230,
            r"D:\Waiting For You.mp3"
        )
    def create_widgets(self):
        self.current_song_label = ttk.Label(self.root, text="Sẵn sàng...", font=("Arial", 14, "bold"))
        self.current_song_label.pack(pady=10)
        self.playlist_frame = ttk.Frame(self.root)
        self.playlist_frame.pack(pady=10, fill="x", expand=True)
        self.playlist_box = tk.Listbox(self.playlist_frame, height=10)
        self.playlist_box.pack(side="left", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(self.playlist_frame, orient="vertical", command=self.playlist_box.yview)
        scrollbar.pack(side="right", fill="y")
        self.playlist_box.config(yscrollcommand=scrollbar.set)
        playback_frame = ttk.Frame(self.root)
        playback_frame.pack(pady=5)
        self.prev_button = ttk.Button(playback_frame, text="⏮", command=self.on_prev_click)
        self.prev_button.grid(row=0, column=0, padx=5)
        self.play_pause_button = ttk.Button(playback_frame, text="▶", command=self.on_play_pause_click)
        self.play_pause_button.grid(row=0, column=1, padx=5)
        self.stop_button = ttk.Button(playback_frame, text="⏹", command=self.on_stop_click)
        self.stop_button.grid(row=0, column=2, padx=5)
        self.next_button = ttk.Button(playback_frame, text="⏭", command=self.on_next_click)
        self.next_button.grid(row=0, column=3, padx=5)
        feature_frame = ttk.Frame(self.root)
        feature_frame.pack(pady=5)
        self.shuffle_button = ttk.Button(feature_frame, text=" Xáo trộn", command=self.on_shuffle_click)
        self.shuffle_button.grid(row=0, column=0, padx=5)
        self.repeat_button = ttk.Button(feature_frame, text=" Lặp (Tắt)", command=self.on_repeat_click)
        self.repeat_button.grid(row=0, column=1, padx=5)
    def update_ui(self):
        """Cập nhật giao diện (Label và Listbox)"""
        if not self.my_playlist.current_song:
            self.current_song_label.config(text="Danh sách trống!")
            return
        if self.player_state == "playing":
            song_info = str(self.my_playlist.current_song)
            self.current_song_label.config(text=f"▶ {song_info}")
        elif self.player_state == "paused":
            song_info = str(self.my_playlist.current_song)
            self.current_song_label.config(text=f"⏸ {song_info}")
        else: 
            self.current_song_label.config(text="Đã dừng. Nhấn Play.")
        self.playlist_box.delete(0, tk.END)
        temp_song = self.my_playlist.head
        index = 0
        while temp_song:
            self.playlist_box.insert(tk.END, str(temp_song))
            if temp_song == self.my_playlist.current_song:
                self.playlist_box.selection_set(index)
                self.playlist_box.activate(index)
            temp_song = temp_song.next
            index += 1
    def load_current_song(self, autoplay=True):
        """Tải file nhạc vào mixer và tùy chọn tự động phát"""
        if not self.my_playlist.current_song:
            return
        filepath = self.my_playlist.current_song.filepath
        try:
            pygame.mixer.music.load(filepath)
            if autoplay:
                pygame.mixer.music.play()
                self.player_state = "playing"
                self.play_pause_button.config(text="⏸") 
            else:
                self.player_state = "stopped"
                self.play_pause_button.config(text="▶") 
        except pygame.error as e:
            print(f"Lỗi khi tải file: {filepath}\n{e}")
            self.current_song_label.config(text=f"Lỗi: Không tìm thấy file")
            self.player_state = "stopped"
        self.update_ui() 
    def on_next_click(self):
        if self.my_playlist.next_song():
            self.load_current_song(autoplay=True) #
        else:
            self.on_stop_click()
    def on_prev_click(self):
        if self.my_playlist.prev_song():
            self.load_current_song(autoplay=True)
    def on_shuffle_click(self):
        self.my_playlist.shuffle_playlist()
        self.load_current_song(autoplay=True) 
    def on_play_pause_click(self):
        """Xử lý logic cho nút Play/Pause"""
        if not self.my_playlist.current_song:
            return
        if self.player_state == "playing":
            pygame.mixer.music.pause()
            self.player_state = "paused"
            self.play_pause_button.config(text="")
        elif self.player_state == "paused":
            pygame.mixer.music.unpause()
            self.player_state = "playing"
            self.play_pause_button.config(text="⏸")
        elif self.player_state == "stopped":
            self.load_current_song(autoplay=True)
        self.update_ui()
    def on_stop_click(self):
        """Dừng phát nhạc hoàn toàn"""
        pygame.mixer.music.stop()
        self.player_state = "stopped"
        self.play_pause_button.config(text="▶")
        self.update_ui()
    def on_repeat_click(self):
        """Bật/tắt chế độ lặp lại"""
        is_repeat_on = self.my_playlist.toggle_repeat()
        if is_repeat_on:
            self.repeat_button.config(text=" Lặp (Bật)")
        else:
            self.repeat_button.config(text=" Lặp (Tắt)")
if __name__ == "__main__":
    root = tk.Tk()
    app = MusicPlayerApp(root)
    root.mainloop()