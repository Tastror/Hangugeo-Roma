import sys
from pathlib import Path

import wx

import hangugeo


def enable_dpi_awareness():
    if sys.platform != "win32":
        return
    import ctypes

    user32 = ctypes.windll.user32
    set_context = getattr(user32, "SetProcessDpiAwarenessContext", None)
    if set_context and set_context(ctypes.c_void_p(-4)):
        return
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except (AttributeError, OSError):
        user32.SetProcessDPIAware()


def load_korean_fonts():
    font_dir = Path(__file__).resolve().with_name("fonts")
    faces = []
    if wx.Font.CanUsePrivateFont():
        for face, filename in (
            ("Gowun Dodum", "GowunDodum-Regular.ttf"),
            ("Gowun Batang", "GowunBatang-Regular.ttf"),
        ):
            path = font_dir / filename
            if path.is_file() and wx.Font.AddPrivateFont(str(path)):
                faces.append(face)
    if wx.FontEnumerator.IsValidFacename("Malgun Gothic"):
        faces.append("Malgun Gothic")
    return faces or [wx.SystemSettings.GetFont(wx.SYS_DEFAULT_GUI_FONT).GetFaceName()]


class HangugeoFrame(wx.Frame):

    placeholder = None

    def __init__(self, *args, **kw):

        korean_fonts = load_korean_fonts()
        # ensure the parent's __init__ is called
        super(HangugeoFrame, self).__init__(*args, **kw)

        self.settings = wx.Config("Hangugeo-Roma")
        self.separator = ""
        selected_font = self.settings.Read("KoreanFont", korean_fonts[0])
        if selected_font not in korean_fonts:
            selected_font = korean_fonts[0]

        # create a panel in the frame
        pnl = wx.Panel(self)

        # create box
        self.hbox = wx.BoxSizer(wx.HORIZONTAL)
        self.type_in_textbox = wx.TextCtrl(pnl, style=wx.TE_MULTILINE)
        self.set_korean_font(selected_font)
        self.hbox.Add(self.type_in_textbox, 1, wx.EXPAND)
        self.show_textbox = wx.TextCtrl(pnl, style=wx.TE_MULTILINE | wx.TE_READONLY)
        self.show_textbox.SetFont(wx.Font(wx.FontInfo(15).FaceName("Segoe UI")))
        self.hbox.Add(self.show_textbox, 1, wx.EXPAND)

        # set box
        pnl.SetSizer(self.hbox)

        # bind type-in box
        self.type_in_textbox.Bind(wx.EVT_TEXT, self.update)

        # create a menu bar
        self.menu_bar_init(korean_fonts, selected_font)

        # create a status bar
        self.CreateStatusBar()
        self.SetStatusText("Welcome to Hangugeo-Roma!")

    # Bars
    def menu_bar_init(self, korean_fonts, selected_font):

        # file menu
        file_menu = wx.Menu()
        usage_item = file_menu.Append(-1, "&Usage...\tCtrl-U", "Usage about this UI")
        separator_menu = wx.Menu()
        self.separator_items = {}
        for separator, label in (("", "None"), ("'", "Apostrophe (')"), ("-", "Hyphen (-)")):
            item = separator_menu.AppendRadioItem(wx.ID_ANY, label)
            self.separator_items[separator] = item
            self.Bind(wx.EVT_MENU, lambda event, value=separator: self.set_separator(value), item)
        self.separator_items[self.separator].Check(True)
        separator_menu.AppendSeparator()
        cycle_item = separator_menu.Append(wx.ID_ANY, "&Cycle\tCtrl-P")
        self.Bind(wx.EVT_MENU, self.on_cycle_separator, cycle_item)
        file_menu.AppendSubMenu(separator_menu, "&Separator")
        font_menu = wx.Menu()
        for face in korean_fonts:
            item = font_menu.AppendRadioItem(wx.ID_ANY, face)
            if face == selected_font:
                item.Check(True)
            self.Bind(wx.EVT_MENU, self.on_font, item)
        file_menu.AppendSubMenu(font_menu, "Korean &Font")
        file_menu.AppendSeparator()
        exit_item = file_menu.Append(wx.ID_EXIT)

        # help menu
        help_menu = wx.Menu()
        about_item = help_menu.Append(wx.ID_ABOUT)

        # Make the menu bar and add the two menus to it. The '&' defines
        # that the next letter is the "mnemonic" for the menu item. On the
        # platforms that support it those letters are underlined and can be
        # triggered from the keyboard.
        menu_bar = wx.MenuBar()
        menu_bar.Append(file_menu, "&Edit")
        menu_bar.Append(help_menu, "&Help")

        # Give the menu bar to the frame
        self.SetMenuBar(menu_bar)

        # Finally, associate a handler function with the EVT_MENU event for
        # each of the menu items. That means that when that menu item is
        # activated then the associated handler function will be called.
        self.Bind(wx.EVT_MENU, self.on_usage, usage_item)
        self.Bind(wx.EVT_MENU, self.on_exit, exit_item)
        self.Bind(wx.EVT_MENU, self.on_about, about_item)

    def on_exit(self, event):
        self.Close(True)

    def on_usage(self, event):
        self.placeholder = None
        wx.MessageBox(
            "Enter Hangul on the left, and the Romanized form will be displayed on the right.",
            "Usage"
        )

    def set_separator(self, separator):
        self.separator = separator
        self.separator_items[separator].Check(True)
        self.update(None)

    def on_cycle_separator(self, event):
        choices = tuple(self.separator_items)
        next_index = (choices.index(self.separator) + 1) % len(choices)
        self.set_separator(choices[next_index])

    def set_korean_font(self, face):
        self.type_in_textbox.SetFont(wx.Font(wx.FontInfo(15).FaceName(face)))

    def on_font(self, event):
        face = self.GetMenuBar().FindItemById(event.GetId()).GetItemLabelText()
        self.set_korean_font(face)
        self.settings.Write("KoreanFont", face)

    def on_about(self, event):
        self.placeholder = None
        wx.MessageBox("Welcome to Hangugeo-Roma!\nAuthor: Tastror", "About Hangugeo-Roma", wx.OK | wx.ICON_INFORMATION)

    def update(self, event):
        self.show_textbox.SetValue(hangugeo.roma(self.type_in_textbox.GetValue(), self.separator)["res_str"])


if __name__ == '__main__':
    enable_dpi_awareness()
    app = wx.App()
    frm = HangugeoFrame(None, title='Hangugeo-Roma')
    frm.Show()
    app.MainLoop()
