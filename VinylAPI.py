"""
Vinyl Audio Database - A Retro Music Discovery App
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import requests
from PIL import Image, ImageTk
from io import BytesIO
import webbrowser
import random

# ============================================================================
# API HANDLER CLASS
# ============================================================================

class MusicAPIHandler:
    """
    Handles all interactions with the iTunes Search API
    """
    
    BASE_URL = "https://itunes.apple.com/search"
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'VinylAudioDB/1.0'
        })
    
    def search_music(self, query, media_type="music", limit=50):
        """
        Search for music using a query string
        
        Args:
            query (str): Search term
            media_type (str): Type of media to search
            limit (int): Maximum number of results
            
        Returns:
            list: List of music items or empty list on error
        """
        try:
            params = {
                'term': query,
                'media': media_type,
                'entity': 'song',
                'limit': limit
            }
            
            response = self.session.get(self.BASE_URL, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            return data.get('results', [])
        
        except requests.exceptions.RequestException as e:
            print(f"API Error: {e}")
            return []
    
    def search_by_artist(self, artist_name, limit=50):
        """Search specifically by artist name"""
        return self.search_music(artist_name, limit=limit)
    
    def search_by_genre(self, genre, limit=50):
        """Search by music genre"""
        return self.search_music(f"{genre}", limit=limit)
    
    def get_random_music(self):
        """Get random music results"""
        random_terms = [
            "rock", "jazz", "blues", "classical", "electronic",
            "pop", "indie", "soul", "funk", "reggae"
        ]
        random_term = random.choice(random_terms)
        results = self.search_music(random_term, limit=20)
        return random.sample(results, min(10, len(results))) if results else []

# ============================================================================
# MUSIC TRACK CLASS
# ============================================================================

class MusicTrack:
    """
    Represents a single music track with all its metadata
    """
    
    def __init__(self, data):
        self.track_name = data.get('trackName', 'Unknown Track')
        self.artist_name = data.get('artistName', 'Unknown Artist')
        self.album_name = data.get('collectionName', 'Unknown Album')
        self.genre = data.get('primaryGenreName', 'Unknown')
        self.release_date = data.get('releaseDate', 'N/A')[:10]
        self.track_time = self._format_time(data.get('trackTimeMillis', 0))
        self.artwork_url = data.get('artworkUrl100', '').replace('100x100', '600x600')
        self.preview_url = data.get('previewUrl', '')
        self.track_price = data.get('trackPrice', 0.0)
        self.currency = data.get('currency', 'USD')
        self.track_url = data.get('trackViewUrl', '')
    
    def _format_time(self, milliseconds):
        """Convert milliseconds to MM:SS format"""
        if milliseconds == 0:
            return "N/A"
        seconds = milliseconds // 1000
        minutes = seconds // 60
        seconds = seconds % 60
        return f"{minutes}:{seconds:02d}"
    
    def get_display_string(self):
        """Get formatted string for display in listbox"""
        return f"{self.track_name} - {self.artist_name}"
    
    def get_full_info(self):
        """Get complete track information as formatted string"""
        info = f"""
╔════════════════════════════════════════════════╗
║            TRACK INFORMATION                   ║
╚════════════════════════════════════════════════╝

🎵 Track:    {self.track_name}
🎤 Artist:   {self.artist_name}
💿 Album:    {self.album_name}
🎸 Genre:    {self.genre}
📅 Released: {self.release_date}
⏱️  Duration: {self.track_time}
💰 Price:    {self.track_price} {self.currency}

"""
        return info

# ============================================================================
# MAIN APPLICATION CLASS
# ============================================================================

class VinylAudioApp:
    """
    Main application class for the Vinyl Audio Database
    Implements a retro vinyl record themed interface
    """
    
    # Retro color scheme inspired by vintage vinyl records
    COLORS = {
        'bg_dark': '#1a1a2e',        # Deep navy
        'bg_medium': '#16213e',      # Dark blue
        'vinyl_black': '#0f0f0f',    # Vinyl black
        'accent_gold': '#e94560',    # Red/Pink accent
        'accent_yellow': '#f4a261',  # Warm orange
        'text_light': '#eaeaea',     # Light text
        'text_dim': '#a8a8a8',       # Dimmed text
        'button_bg': '#533483',      # Purple
        'button_hover': '#694c9e'    # Light purple
    }
    
    def __init__(self, root):
        """
        Initialize the main application
        
        Args:
            root: Tkinter root window
        """
        self.root = root
        self.api_handler = MusicAPIHandler()
        self.current_tracks = []
        self.current_selection = None
        self.current_album_art = None
        
        self._setup_window()
        self._create_widgets()
        self._apply_styles()
        
        # Show welcome message
        self._show_welcome()
    
    def _setup_window(self):
        """Configure the main window"""
        self.root.title("🎵 Vinyl Audio Database - Retro Music Discovery")
        self.root.geometry("1200x800")
        self.root.configure(bg=self.COLORS['bg_dark'])
        self.root.resizable(True, True)
        
        # Center window on screen
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (1200 // 2)
        y = (self.root.winfo_screenheight() // 2) - (800 // 2)
        self.root.geometry(f"1200x800+{x}+{y}")
    
    def _create_widgets(self):
        """Create all GUI widgets"""
        
        # ============ HEADER SECTION ============
        header_frame = tk.Frame(self.root, bg=self.COLORS['vinyl_black'], height=100)
        header_frame.pack(fill='x', padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        # Title with retro styling
        title_label = tk.Label(
            header_frame,
            text="🎵 VINYL AUDIO DATABASE 🎵",
            font=('Courier New', 28, 'bold'),
            bg=self.COLORS['vinyl_black'],
            fg=self.COLORS['accent_gold']
        )
        title_label.pack(pady=20)
        
        subtitle = tk.Label(
            header_frame,
            text="~ Discover Classic & Modern Music ~",
            font=('Courier New', 12, 'italic'),
            bg=self.COLORS['vinyl_black'],
            fg=self.COLORS['text_dim']
        )
        subtitle.pack()
        
        # ============ MAIN CONTENT AREA ============
        content_frame = tk.Frame(self.root, bg=self.COLORS['bg_dark'])
        content_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # ---- LEFT PANEL (Search & Controls) ----
        left_panel = tk.Frame(content_frame, bg=self.COLORS['bg_medium'], width=400)
        left_panel.pack(side='left', fill='both', padx=(0, 10), pady=0)
        
        # Search Section
        search_frame = tk.LabelFrame(
            left_panel,
            text="🔍 SEARCH MUSIC",
            font=('Courier New', 14, 'bold'),
            bg=self.COLORS['bg_medium'],
            fg=self.COLORS['accent_yellow'],
            bd=2,
            relief='groove'
        )
        search_frame.pack(fill='x', padx=10, pady=10)
        
        # Search Entry
        tk.Label(
            search_frame,
            text="Enter Artist, Song, or Album:",
            font=('Courier New', 10),
            bg=self.COLORS['bg_medium'],
            fg=self.COLORS['text_light']
        ).pack(anchor='w', padx=10, pady=(10, 5))
        
        self.search_entry = tk.Entry(
            search_frame,
            font=('Courier New', 12),
            bg=self.COLORS['vinyl_black'],
            fg=self.COLORS['text_light'],
            insertbackground=self.COLORS['accent_gold']
        )
        self.search_entry.pack(fill='x', padx=10, pady=5)
        self.search_entry.bind('<Return>', lambda e: self.perform_search())
        
        # Search Button
        search_btn = tk.Button(
            search_frame,
            text="🎵 SEARCH",
            font=('Courier New', 11, 'bold'),
            bg=self.COLORS['button_bg'],
            fg=self.COLORS['text_light'],
            activebackground=self.COLORS['button_hover'],
            cursor='hand2',
            command=self.perform_search
        )
        search_btn.pack(fill='x', padx=10, pady=10)
        
        # Genre Browser Section
        genre_frame = tk.LabelFrame(
            left_panel,
            text="🎸 BROWSE BY GENRE",
            font=('Courier New', 14, 'bold'),
            bg=self.COLORS['bg_medium'],
            fg=self.COLORS['accent_yellow'],
            bd=2,
            relief='groove'
        )
        genre_frame.pack(fill='x', padx=10, pady=10)
        
        genres = [
            "Rock", "Pop", "Jazz", "Classical", "Hip-Hop",
            "Electronic", "Country", "Blues", "R&B", "Indie"
        ]
        
        # Create genre buttons in grid
        for i, genre in enumerate(genres):
            btn = tk.Button(
                genre_frame,
                text=genre,
                font=('Courier New', 9),
                bg=self.COLORS['vinyl_black'],
                fg=self.COLORS['text_light'],
                activebackground=self.COLORS['button_hover'],
                cursor='hand2',
                command=lambda g=genre: self.browse_by_genre(g)
            )
            row = i // 2
            col = i % 2
            btn.grid(row=row, column=col, padx=5, pady=5, sticky='ew')
        
        genre_frame.grid_columnconfigure(0, weight=1)
        genre_frame.grid_columnconfigure(1, weight=1)
        
        # Quick Actions
        actions_frame = tk.LabelFrame(
            left_panel,
            text="⚡ QUICK ACTIONS",
            font=('Courier New', 14, 'bold'),
            bg=self.COLORS['bg_medium'],
            fg=self.COLORS['accent_yellow'],
            bd=2,
            relief='groove'
        )
        actions_frame.pack(fill='x', padx=10, pady=10)
        
        random_btn = tk.Button(
            actions_frame,
            text="🎲 SURPRISE ME!",
            font=('Courier New', 11, 'bold'),
            bg=self.COLORS['accent_gold'],
            fg='white',
            activebackground='#ff6b7a',
            cursor='hand2',
            command=self.get_random_tracks
        )
        random_btn.pack(fill='x', padx=10, pady=10)
        
        clear_btn = tk.Button(
            actions_frame,
            text="🗑️ CLEAR RESULTS",
            font=('Courier New', 11),
            bg=self.COLORS['vinyl_black'],
            fg=self.COLORS['text_light'],
            activebackground='#2a2a2a',
            cursor='hand2',
            command=self.clear_results
        )
        clear_btn.pack(fill='x', padx=10, pady=(0, 10))
        
        # ---- CENTER PANEL (Results List) ----
        center_panel = tk.Frame(content_frame, bg=self.COLORS['bg_medium'])
        center_panel.pack(side='left', fill='both', expand=True, padx=(0, 10))
        
        results_label = tk.Label(
            center_panel,
            text="📀 TRACK LISTING",
            font=('Courier New', 14, 'bold'),
            bg=self.COLORS['bg_medium'],
            fg=self.COLORS['accent_yellow']
        )
        results_label.pack(pady=10)
        
        # Results Listbox with Scrollbar
        listbox_frame = tk.Frame(center_panel, bg=self.COLORS['bg_medium'])
        listbox_frame.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        scrollbar = tk.Scrollbar(listbox_frame)
        scrollbar.pack(side='right', fill='y')
        
        self.results_listbox = tk.Listbox(
            listbox_frame,
            font=('Courier New', 10),
            bg=self.COLORS['vinyl_black'],
            fg=self.COLORS['text_light'],
            selectbackground=self.COLORS['accent_gold'],
            selectforeground='white',
            yscrollcommand=scrollbar.set,
            activestyle='none'
        )
        self.results_listbox.pack(side='left', fill='both', expand=True)
        scrollbar.config(command=self.results_listbox.yview)
        
        self.results_listbox.bind('<<ListboxSelect>>', self.on_track_select)
        
        # Results counter
        self.results_count_label = tk.Label(
            center_panel,
            text="No results yet",
            font=('Courier New', 10),
            bg=self.COLORS['bg_medium'],
            fg=self.COLORS['text_dim']
        )
        self.results_count_label.pack(pady=5)
        
        # ---- RIGHT PANEL (Track Details) ----
        right_panel = tk.Frame(content_frame, bg=self.COLORS['bg_medium'], width=350)
        right_panel.pack(side='right', fill='both', padx=0, pady=0)
        right_panel.pack_propagate(False)
        
        details_label = tk.Label(
            right_panel,
            text="🎧 TRACK DETAILS",
            font=('Courier New', 14, 'bold'),
            bg=self.COLORS['bg_medium'],
            fg=self.COLORS['accent_yellow']
        )
        details_label.pack(pady=10)
        
        # Album Art Display
        self.album_art_label = tk.Label(
            right_panel,
            bg=self.COLORS['vinyl_black'],
            width=30,
            height=15
        )
        self.album_art_label.pack(padx=10, pady=10)
        
        # Track Info Display
        self.info_text = scrolledtext.ScrolledText(
            right_panel,
            font=('Courier New', 10),
            bg=self.COLORS['vinyl_black'],
            fg=self.COLORS['text_light'],
            wrap='word',
            height=15,
            state='disabled'
        )
        self.info_text.pack(fill='both', expand=True, padx=10, pady=(0, 10))
        
        # Action Buttons
        button_frame = tk.Frame(right_panel, bg=self.COLORS['bg_medium'])
        button_frame.pack(fill='x', padx=10, pady=(0, 10))
        
        self.preview_btn = tk.Button(
            button_frame,
            text="▶️ PREVIEW",
            font=('Courier New', 10, 'bold'),
            bg=self.COLORS['button_bg'],
            fg=self.COLORS['text_light'],
            state='disabled',
            cursor='hand2',
            command=self.preview_track
        )
        self.preview_btn.pack(fill='x', pady=5)
        
        self.itunes_btn = tk.Button(
            button_frame,
            text="🔗 VIEW IN ITUNES",
            font=('Courier New', 10),
            bg=self.COLORS['vinyl_black'],
            fg=self.COLORS['text_light'],
            state='disabled',
            cursor='hand2',
            command=self.open_in_itunes
        )
        self.itunes_btn.pack(fill='x', pady=5)
        
        # ============ FOOTER ============
        footer = tk.Label(
            self.root,
            text="Made with ♥ for Music Lovers | Powered by iTunes API",
            font=('Courier New', 9),
            bg=self.COLORS['vinyl_black'],
            fg=self.COLORS['text_dim']
        )
        footer.pack(fill='x', pady=5)
    
    def _apply_styles(self):
        """Apply additional styling and configurations"""
        style = ttk.Style()
        style.theme_use('clam')
    
    def _show_welcome(self):
        """Display welcome message"""
        welcome_text = """
╔════════════════════════════════════════════════╗
║     WELCOME TO VINYL AUDIO DATABASE!          ║
╚════════════════════════════════════════════════╝

🎵 Search for your favorite artists and songs
🎸 Browse music by genre
🎲 Discover random tracks
💿 View album artwork and track details

Start by entering a search term or clicking
a genre button to begin your musical journey!

"""
        self._update_info_display(welcome_text)
    
    def perform_search(self):
        """Execute search based on user input"""
        query = self.search_entry.get().strip()
        
        if not query:
            messagebox.showwarning("Empty Search", "Please enter a search term!")
            return
        
        self._show_loading("Searching...")
        
        # Perform API search
        results = self.api_handler.search_music(query)
        
        if results:
            self._display_results(results)
            messagebox.showinfo("Search Complete", f"Found {len(results)} tracks!")
        else:
            messagebox.showinfo("No Results", "No tracks found. Try a different search term.")
            self.clear_results()
    
    def browse_by_genre(self, genre):
        """Browse music by selected genre"""
        self._show_loading(f"Loading {genre} music...")
        
        results = self.api_handler.search_by_genre(genre)
        
        if results:
            self._display_results(results)
            messagebox.showinfo("Genre Search", f"Found {len(results)} {genre} tracks!")
        else:
            messagebox.showinfo("No Results", f"No {genre} tracks found.")
    
    def get_random_tracks(self):
        """Get random music tracks"""
        self._show_loading("Finding random tracks...")
        
        results = self.api_handler.get_random_music()
        
        if results:
            self._display_results(results)
        else:
            messagebox.showinfo("Error", "Could not fetch random tracks.")
    
    def _display_results(self, results):
        """Display search results in the listbox"""
        # Clear previous results
        self.results_listbox.delete(0, tk.END)
        self.current_tracks = []
        
        # Convert API results to MusicTrack objects
        for result in results:
            track = MusicTrack(result)
            self.current_tracks.append(track)
            self.results_listbox.insert(tk.END, track.get_display_string())
        
        # Update counter
        self.results_count_label.config(
            text=f"Found {len(results)} tracks",
            fg=self.COLORS['accent_yellow']
        )
    
    def on_track_select(self, event):
        """Handle track selection from listbox"""
        selection = self.results_listbox.curselection()
        
        if selection:
            index = selection[0]
            self.current_selection = self.current_tracks[index]
            self._display_track_details(self.current_selection)
            
            # Enable buttons
            self.preview_btn.config(state='normal', bg=self.COLORS['button_bg'])
            self.itunes_btn.config(state='normal', bg=self.COLORS['button_bg'])
    
    def _display_track_details(self, track):
        """Display detailed information about selected track"""
        # Update info text
        self._update_info_display(track.get_full_info())
        
        # Load and display album art
        if track.artwork_url:
            self._load_album_art(track.artwork_url)
        else:
            self.album_art_label.config(
                image='',
                text='No Artwork Available',
                fg=self.COLORS['text_dim']
            )
    
    def _load_album_art(self, url):
        """Load and display album artwork from URL"""
        try:
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            
            image_data = Image.open(BytesIO(response.content))
            image_data = image_data.resize((250, 250), Image.Resampling.LANCZOS)
            
            photo = ImageTk.PhotoImage(image_data)
            self.album_art_label.config(image=photo, text='')
            self.album_art_label.image = photo  # Keep reference
            
        except Exception as e:
            print(f"Error loading album art: {e}")
            self.album_art_label.config(
                image='',
                text='Artwork Unavailable',
                fg=self.COLORS['text_dim']
            )
    
    def _update_info_display(self, text):
        """Update the info text area with new content"""
        self.info_text.config(state='normal')
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(1.0, text)
        self.info_text.config(state='disabled')
    
    def preview_track(self):
        """Open track preview in browser"""
        if self.current_selection and self.current_selection.preview_url:
            webbrowser.open(self.current_selection.preview_url)
        else:
            messagebox.showinfo("No Preview", "Preview not available for this track.")
    
    def open_in_itunes(self):
        """Open track in iTunes"""
        if self.current_selection and self.current_selection.track_url:
            webbrowser.open(self.current_selection.track_url)
        else:
            messagebox.showinfo("No Link", "iTunes link not available.")
    
    def clear_results(self):
        """Clear all results and reset the interface"""
        self.results_listbox.delete(0, tk.END)
        self.current_tracks = []
        self.current_selection = None
        self.search_entry.delete(0, tk.END)
        
        self.results_count_label.config(
            text="No results yet",
            fg=self.COLORS['text_dim']
        )
        
        self.album_art_label.config(image='', text='')
        self.preview_btn.config(state='disabled', bg=self.COLORS['vinyl_black'])
        self.itunes_btn.config(state='disabled', bg=self.COLORS['vinyl_black'])
        
        self._show_welcome()
    
    def _show_loading(self, message):
        """Show loading message"""
        self._update_info_display(f"\n\n    ⏳ {message}\n\n    Please wait...")

# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

def main():
    """Main application entry point"""
    root = tk.Tk()
    app = VinylAudioApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
