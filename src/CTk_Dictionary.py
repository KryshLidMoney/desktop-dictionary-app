import customtkinter
from customtkinter import filedialog
from PIL import Image
import sqlite3
import webbrowser
import random
import os
import time
import shutil
import re


root = customtkinter.CTk(fg_color='#D3FFCF')
root.geometry('950x850')
root.title('My dictionary')
root.resizable(width=False, height=False)

correct_answers_inarow_count = 0
page_classic = 0
page_no_contx = 0
page_no_pic = 0
page_lvl_0 = 0
page_lvl_1 = 0
page_lvl_2 = 0
page_lvl_3 = 0
page_lvl_4 = 0
page_lvl_5 = 0
query_state = 'all words'
state_menu = 'main menu'
quiz_widgets_container = []
current_folder = os.getcwd()
changepic_filepath = f'{current_folder}\\pics\\placeholder.jpg'
template = f'{current_folder}\\pics\\placeholder.jpg'

conn = sqlite3.connect('WordsDB.sqlite')
cur = conn.cursor()

cur.execute('''
    CREATE TABLE IF NOT EXISTS Words (
    Word TEXT,
    Translation TEXT,
    Context TEXT,
    Status INTEGER,
    Timer INTEGER,
    PICLINK TEXT,
    ID INTEGER PRIMARY KEY
    )
    ''')

cur.execute('''CREATE TABLE IF NOT EXISTS Quiz (
        quizcount INTEGER,
        browserpath TEXT
    )''')

cur.execute("SELECT COUNT(*) FROM Quiz")
count = cur.fetchone()[0]

if count == 0:
    cur.execute('INSERT INTO Quiz (quizcount) VALUES (0)')

conn.commit()


class WordBox:
    button_container = []
    instances = []

    def __init__(self,
                 word='',
                 translation='',
                 context='',
                 img_path=f'{current_folder}\\pics\\placeholder.jpg',
                 word_id=''):
        word_fontsize = 23
        translation_fontsize = 23
        context_fontsize = 16
        self.word_id = word_id

        try:
            self.label_image = customtkinter.CTkImage(
                Image.open(f'{current_folder}\\pics\\{img_path}'),
                size=(150, 150))
        except:
            self.label_image = customtkinter.CTkImage(
                Image.open(f'{current_folder}\\pics\\placeholder.jpg'),
                size=(150, 150))
            conn = sqlite3.connect('WordsDB.sqlite')
            cur = conn.cursor()
            cur.execute('''UPDATE Words SET PICLINK = NULL WHERE PICLINK = ?''', (img_path,))
            conn.commit()

        if len(word) > 42:
            word_fontsize = 17
            needed_space_char_pos = word[:58].rfind(' ')
            word = list(word)
            word[needed_space_char_pos] = '\n'
            word = ''.join(word)

        if len(translation) > 42:
            translation_fontsize = 17
            needed_space_char_pos = translation[:58].rfind(' ')
            translation = list(translation)
            translation[needed_space_char_pos] = '\n'
            translation = ''.join(translation)

        context = context.replace('\n', ' ')
        if len(context) > 92:
            context_fontsize = 13
            mid_position = len(context) // 2
            space_char_find = context.find(' ')
            if space_char_find == -1:
                context = list(context)
                context.insert(mid_position, ' ')
                context = ''.join(context)
                context = context.replace(' ', '\n')
                context = ''.join(context)
            else:
                needed_space_char_pos = context[:120].rfind(' ')
                context = list(context)
                context[needed_space_char_pos] = '\n'
                context = ''.join(context)

        self.outer_frame = customtkinter.CTkFrame(master=scroll_frame, width=900, height=150, fg_color='#AED5D5')
        self.outer_frame.pack(pady=12, padx=10, side='top')

        self.inner_LabelWord = customtkinter.CTkLabel(master=self.outer_frame,
                                                      text=word,
                                                      fg_color='#C9D1D8',
                                                      text_color='#0B7BDE',
                                                      font=('Arial Black', word_fontsize),
                                                      width=650, height=50, anchor='nw', compound='left',
                                                      justify='left')
        self.inner_LabelWord.grid(row=0, column=0)

        self.inner_LabelTranslation = customtkinter.CTkLabel(master=self.outer_frame,
                                                             text=translation,
                                                             fg_color='#C9D1D8',
                                                             text_color='black',
                                                             font=('Yu Gothic UI Semibold', translation_fontsize),
                                                             width=650, height=50, anchor='nw', compound='left',
                                                             justify='left')
        self.inner_LabelTranslation.grid(row=1, column=0)
        self.inner_LabelContext = customtkinter.CTkLabel(master=self.outer_frame,
                                                         text=context,
                                                         fg_color='#908D8B',
                                                         text_color='black',
                                                         font=('Dubai', context_fontsize),
                                                         width=650, height=50, anchor='nw', compound='left',
                                                         justify='left')
        self.inner_LabelContext.grid(row=2, column=0)
        self.inner_PicFrame = customtkinter.CTkFrame(master=self.outer_frame, fg_color='#48E5E0', width=150, height=150)
        self.inner_PicFrame.grid(row=0, column=1, rowspan=3)
        self.inner_PicLabel = customtkinter.CTkLabel(master=self.inner_PicFrame, image=self.label_image, text='')
        self.inner_PicLabel.pack()

        if switch_var.get() == 'on':
            self.inner_Button = customtkinter.CTkButton(master=self.outer_frame, width=50, height=150, text='O',
                                                        font=('', 20), fg_color='#BEC6CC', hover_color='#FFA60B',
                                                        state='normal', command=lambda: optionbutton_menu(self.word_id))
        elif switch_var.get() == 'off':
            self.inner_Button = customtkinter.CTkButton(master=self.outer_frame, width=50, height=150, text='O',
                                                        font=('', 20), fg_color='#BEC6CC', hover_color='#FFA60B',
                                                        state='disabled',
                                                        command=lambda: optionbutton_menu(self.word_id))
        self.inner_Button.grid(row=0, column=2, rowspan=3)
        self.button_container.append(self.inner_Button)
        self.instances.append(self)


def create_wordboxes(set_of_instances):
    for word in set_of_instances:
        if word[2] is None and word[3] is None:
            WordBox(
                word=word[0],
                translation=word[1],
                context='',
                word_id=word[4]
            )
        elif word[2] is None:
            WordBox(
                word=word[0],
                translation=word[1],
                context='',
                img_path=word[3],
                word_id=word[4]
            )
        elif word[3] is None:
            WordBox(
                word=word[0],
                translation=word[1],
                context=word[2],
                img_path=template,
                word_id=word[4],
            )
        else:
            WordBox(
                word=word[0],
                translation=word[1],
                context=word[2],
                img_path=word[3],
                word_id=word[4])


def replace_slsh_to_bslsh(path):
    result = path.replace('/', '\\')
    return result


def switcher():
    if switch_var.get() == 'on':
        for i in WordBox.button_container:
            i.configure(state='normal')
        tab5_button1.configure(state='normal')
        tab5_button2.configure(state='normal')
    if switch_var.get() == 'off':
        for i in WordBox.button_container:
            i.configure(state='disabled')
        tab5_button1.configure(state='disabled')
        tab5_button2.configure(state='disabled')


def start_program():
    conn = sqlite3.connect('WordsDB.sqlite')
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM Words")
    total_words = cur.fetchone()[0]

    if total_words == 0:
        cur.close()
        conn.close()
        # show_empty_dictionary_message()
        return

    cur.execute('''SELECT Word, Translation, Context, PICLINK,
     ID FROM Words ORDER BY ID DESC LIMIT 29 OFFSET ?''', (page_classic * 29,))
    recs = cur.fetchall()
    cur.close()
    create_wordboxes(recs)


def changepic(label_image, inner_picframe, inner_piclabel, option_frame):
    global changepic_filepath
    changepic_filepath = filedialog.askopenfilename()
    file_formats = ['jpg', 'png', 'jpeg', 'JPG']

    if changepic_filepath == '' or changepic_filepath.split('.')[1] not in file_formats:
        return
    label_image = customtkinter.CTkImage(
            Image.open(changepic_filepath),
            size=(150, 150))
    inner_piclabel.destroy()
    inner_picframe.destroy()
    inner_picframe = customtkinter.CTkFrame(master=option_frame, fg_color='#48E5E0', width=150, height=150)
    inner_picframe.place(relx=0.68, rely=0.03)
    inner_piclabel = customtkinter.CTkLabel(master=inner_picframe, image=label_image, text='')
    inner_piclabel.pack()


def save_changes_button(option_word_entry, option_translation_entry,
                        option_context_entry, word_id,
                        inner_picframe, inner_piclabel, button_option_changepic,
                        button_option_savechanges, option_frame, label_image,
                        level_option_number, delete_word_button, button_option_google_it
                        ):
    word_content = option_word_entry.get()
    translation_content = option_translation_entry.get()
    context_content = option_context_entry.get()
    if len(context_content) > 220 or len(word_content) > 115 or len(translation_content) > 115:
        return
    global state_menu, changepic_filepath
    state_menu = 'main menu'
    options_box.configure(state='normal')

    conn = sqlite3.connect('WordsDB.sqlite')
    cur = conn.cursor()
    word_content = option_word_entry.get()
    translation_content = option_translation_entry.get()
    context_content = option_context_entry.get()

    if changepic_filepath != template and changepic_filepath != '':
        if f'{os.getcwd()}\\pics' in replace_slsh_to_bslsh(changepic_filepath):
            cur.execute('''UPDATE Words SET Word = ?, Translation = ?, Context = ?, PICLINK = ? WHERE ID = ? ''',
                        (word_content, translation_content, context_content, changepic_filepath, word_id))
        else:
            picture_name = changepic_filepath.split('/')[-1]
            file_destination = f'{os.getcwd()}\\pics\\' + picture_name
            shutil.copyfile(changepic_filepath, file_destination)
            image = Image.open(file_destination)
            new_image = image.resize((150, 150))
            os.remove(file_destination)
            new_image.save(file_destination)
            cur.execute('''UPDATE Words SET Word = ?, Translation = ?, Context = ?, PICLINK = ? WHERE ID = ? ''',
                        (word_content, translation_content, context_content, picture_name, word_id))
    elif changepic_filepath == template or changepic_filepath == '':
        cur.execute('''UPDATE Words SET Word = ?, Translation = ?, Context = ? WHERE ID = ? ''',
                    (word_content, translation_content, context_content, word_id))
    conn.commit()
    if query_state == 'all words':
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('SELECT Word, Translation, Context, PICLINK, ID FROM Words ORDER BY ID DESC LIMIT 29 OFFSET ?',
                    (page_classic * 29,))

    elif query_state == 'w/o context':
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                             ID FROM Words WHERE Context IS NULL ORDER BY ID DESC LIMIT 29 OFFSET ?''',
                    (page_no_contx * 29,))

    elif query_state == 'w/o picture':
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                             ID FROM Words WHERE PICLINK IS NULL ORDER BY ID DESC LIMIT 29 OFFSET ?''',
                    (page_no_pic * 29,))

    elif query_state == 'lvl 0':
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                             ID FROM Words WHERE Status = 0 ORDER BY ID DESC LIMIT 29 OFFSET ?''',
                    (page_lvl_0 * 29,))

    elif query_state == 'lvl 1':
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                             ID FROM Words WHERE Status = 1 ORDER BY ID DESC LIMIT 29 OFFSET ?''',
                    (page_lvl_1 * 29,))

    elif query_state == 'lvl 2':
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                             ID FROM Words WHERE Status = 2 ORDER BY ID DESC LIMIT 29 OFFSET ?''',
                    (page_lvl_2 * 29,))

    elif query_state == 'lvl 3':
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                             ID FROM Words WHERE Status = 3 ORDER BY ID DESC LIMIT 29 OFFSET ?''',
                    (page_lvl_3 * 29,))

    elif query_state == 'lvl 4':
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                             ID FROM Words WHERE Status = 4 ORDER BY ID DESC LIMIT 29 OFFSET ?''',
                    (page_lvl_4 * 29,))

    elif query_state == 'lvl 5':
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                             ID FROM Words WHERE Status = 5 ORDER BY ID DESC LIMIT 29 OFFSET ?''',
                    (page_lvl_5 * 29,))

    elif query_state == 'random 10':
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                     ID FROM Words ORDER BY RANDOM() LIMIT 10''')

    recs = cur.fetchall()
    conn.commit()
    cur.close()
    option_word_entry.destroy()
    option_translation_entry.destroy()
    option_context_entry.destroy()
    level_option_number.destroy()
    inner_picframe.destroy()
    inner_piclabel.destroy()
    button_option_changepic.destroy()
    button_option_savechanges.destroy()
    delete_word_button.destroy()
    button_option_google_it.destroy()
    option_frame.destroy()

    changepic_filepath = template

    create_wordboxes(recs)


def rightbutton():
    global page_classic
    global page_no_contx
    global page_no_pic
    global state_menu
    global query_state
    global page_lvl_0, page_lvl_1, page_lvl_2, page_lvl_3, page_lvl_4, page_lvl_5
    if state_menu != 'main menu':
        return
    if query_state == 'random 10':
        return
    if query_state == 'all words':
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        page_classic += 1
        cur.execute('SELECT Word, Translation, Context, PICLINK, ID FROM Words ORDER BY ID DESC LIMIT 29 OFFSET ?',
                    (page_classic * 29,))
        recs = cur.fetchall()
        cur.close()

    elif query_state == 'w/o context':
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        page_no_contx += 1
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                             ID FROM Words WHERE Context IS NULL ORDER BY ID DESC LIMIT 29 OFFSET ?''',
                    (page_no_contx * 29,))
        recs = cur.fetchall()
        cur.close()

    elif query_state == 'w/o picture':
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        page_no_pic += 1
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                             ID FROM Words WHERE PICLINK IS NULL ORDER BY ID DESC LIMIT 29 OFFSET ?''',
                    (page_no_pic * 29,))
        recs = cur.fetchall()
        cur.close()

    elif query_state == 'lvl 0':
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        page_lvl_0 += 1
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                             ID FROM Words WHERE Status = 0 ORDER BY ID DESC LIMIT 29 OFFSET ?''',
                    (page_lvl_0 * 29,))
        recs = cur.fetchall()
        cur.close()

    elif query_state == 'lvl 1':
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        page_lvl_1 += 1
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                             ID FROM Words WHERE Status = 1 ORDER BY ID DESC LIMIT 29 OFFSET ?''',
                    (page_lvl_1 * 29,))
        recs = cur.fetchall()
        cur.close()

    elif query_state == 'lvl 2':
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        page_lvl_2 += 1
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                             ID FROM Words WHERE Status = 2 ORDER BY ID DESC LIMIT 29 OFFSET ?''',
                    (page_lvl_2 * 29,))
        recs = cur.fetchall()
        cur.close()

    elif query_state == 'lvl 3':
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        page_lvl_3 += 1
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                             ID FROM Words WHERE Status = 3 ORDER BY ID DESC LIMIT 29 OFFSET ?''',
                    (page_lvl_3 * 29,))
        recs = cur.fetchall()
        cur.close()

    elif query_state == 'lvl 4':
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        page_lvl_4 += 1
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                             ID FROM Words WHERE Status = 4 ORDER BY ID DESC LIMIT 29 OFFSET ?''',
                    (page_lvl_4 * 29,))
        recs = cur.fetchall()
        cur.close()

    elif query_state == 'lvl 5':
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        page_lvl_5 += 1
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                             ID FROM Words WHERE Status = 5 ORDER BY ID DESC LIMIT 29 OFFSET ?''',
                    (page_lvl_5 * 29,))
        recs = cur.fetchall()
        cur.close()

    for instance in WordBox.instances:
        instance.inner_Button.destroy()
        instance.outer_frame.destroy()
        instance.inner_PicFrame.destroy()
        instance.inner_LabelContext.destroy()
        instance.inner_LabelTranslation.destroy()
        instance.inner_LabelWord.destroy()
    WordBox.button_container.clear()
    WordBox.instances.clear()

    create_wordboxes(recs)


def lefttbutton():
    global page_classic
    global page_no_contx
    global page_no_pic
    global state_menu
    global query_state
    global page_lvl_0, page_lvl_1, page_lvl_2, page_lvl_3, page_lvl_4, page_lvl_5
    if state_menu != 'main menu':
        return
    if query_state == 'random 10':
        return
    if query_state == 'all words':
        if page_classic > 0:
            page_classic -= 1
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('SELECT Word, Translation, Context, PICLINK, ID FROM Words ORDER BY ID DESC LIMIT 29 OFFSET ?',
                    (page_classic * 29,))
        recs = cur.fetchall()
        cur.close()
    elif query_state == 'w/o context':
        if page_no_contx > 0:
            page_no_contx -= 1
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                                     ID FROM Words WHERE Context IS NULL ORDER BY ID DESC LIMIT 29 OFFSET ?''',
                    (page_no_contx * 29,))
        recs = cur.fetchall()
        cur.close()
    elif query_state == 'w/o picture':
        if page_no_pic > 0:
            page_no_pic -= 1
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                                     ID FROM Words WHERE PICLINK IS NULL ORDER BY ID DESC LIMIT 29 OFFSET ?''',
                    (page_no_pic * 29,))
        recs = cur.fetchall()
        cur.close()
    elif query_state == 'lvl 0':
        if page_lvl_0 > 0:
            page_lvl_0 -= 1
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                             ID FROM Words WHERE Status = 0 ORDER BY ID DESC LIMIT 29 OFFSET ?''',
                    (page_lvl_0 * 29,))
        recs = cur.fetchall()
        cur.close()
    elif query_state == 'lvl 1':
        if page_lvl_1 > 0:
            page_lvl_1 -= 1
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                             ID FROM Words WHERE Status = 1 ORDER BY ID DESC LIMIT 29 OFFSET ?''',
                    (page_lvl_1 * 29,))
        recs = cur.fetchall()
        cur.close()
    elif query_state == 'lvl 2':
        if page_lvl_2 > 0:
            page_lvl_2 -= 1
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                             ID FROM Words WHERE Status = 2 ORDER BY ID DESC LIMIT 29 OFFSET ?''',
                    (page_lvl_2 * 29,))
        recs = cur.fetchall()
        cur.close()
    elif query_state == 'lvl 3':
        if page_lvl_3 > 0:
            page_lvl_3 -= 1
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                             ID FROM Words WHERE Status = 3 ORDER BY ID DESC LIMIT 29 OFFSET ?''',
                    (page_lvl_3 * 29,))
        recs = cur.fetchall()
        cur.close()
    elif query_state == 'lvl 4':
        if page_lvl_4 > 0:
            page_lvl_4 -= 1
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                             ID FROM Words WHERE Status = 4 ORDER BY ID DESC LIMIT 29 OFFSET ?''',
                    (page_lvl_4 * 29,))
        recs = cur.fetchall()
        cur.close()
    elif query_state == 'lvl 5':
        if page_lvl_5 > 0:
            page_lvl_5 -= 1
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                             ID FROM Words WHERE Status = 5 ORDER BY ID DESC LIMIT 29 OFFSET ?''',
                    (page_lvl_5 * 29,))
        recs = cur.fetchall()
        cur.close()

    for instance in WordBox.instances:
        instance.inner_Button.destroy()
        instance.outer_frame.destroy()
        instance.inner_PicFrame.destroy()
        instance.inner_LabelContext.destroy()
        instance.inner_LabelTranslation.destroy()
        instance.inner_LabelWord.destroy()
    WordBox.button_container.clear()
    WordBox.instances.clear()

    create_wordboxes(recs)


def find_word_button():
    global state_menu
    if state_menu != 'main menu':
        return
    conn = sqlite3.connect('WordsDB.sqlite')
    cur = conn.cursor()
    word = find_words_entry.get()
    if word == '' or len(word) < 3:
        cur.close()
        return
    word = word.lower()
    if bool(re.search('[a-z]', word)) is True:
        word = '%' + word + '%'
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
         ID FROM Words WHERE  Word LIKE ? ORDER BY LENGTH(Word) ''',
                    (word,))
    elif bool(re.search('[а-я]', word)) is True:
        word = '%' + word + '%'
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                 ID FROM Words WHERE  Translation LIKE ? ORDER BY LENGTH(Translation) ''',
                    (word,))
    else:
        cur.close()
        return
    recs = cur.fetchall()
    if len(recs) == 0:
        cur.close()
        return
    else:
        cur.close()
        for instance in WordBox.instances:
            instance.inner_Button.destroy()
            instance.outer_frame.destroy()
            instance.inner_PicFrame.destroy()
            instance.inner_LabelContext.destroy()
            instance.inner_LabelTranslation.destroy()
            instance.inner_LabelWord.destroy()
        WordBox.button_container.clear()
        WordBox.instances.clear()

        create_wordboxes(recs)


def delete_word_button_func(option_word_entry, option_translation_entry,
                            option_context_entry, word_id,
                            inner_picframe, inner_piclabel, button_option_changepic,
                            button_option_savechanges, option_frame,
                            level_option_number, delete_word_button, button_option_google_it):
    global state_menu
    if find_words_entry.get() != 'del':
        return
    else:
        options_box.configure(state='normal')
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('''DELETE FROM Words WHERE ID = ?''', (word_id,))
        conn.commit()
        cur.execute('SELECT Word, Translation, Context, PICLINK, ID FROM Words ORDER BY ID DESC LIMIT 29 OFFSET ?',
                    (page_classic * 29,))
        recs = cur.fetchall()
        cur.close()
        option_word_entry.destroy()
        option_translation_entry.destroy()
        option_context_entry.destroy()
        level_option_number.destroy()
        inner_picframe.destroy()
        inner_piclabel.destroy()
        button_option_changepic.destroy()
        button_option_savechanges.destroy()
        delete_word_button.destroy()
        button_option_google_it.destroy()
        option_frame.destroy()
        state_menu = 'main menu'

        create_wordboxes(recs)


def add_instance():
    global state_menu
    if state_menu != 'main menu':
        return
    conn = sqlite3.connect('WordsDB.sqlite')
    cur = conn.cursor()
    cur.execute('''INSERT INTO Words (Word, Translation, Context, Status, Timer, PICLINK) VALUES ('', '',
    '', 1, 0, NULL)''')
    conn.commit()
    cur.execute('SELECT Word, Translation, Context, PICLINK, ID FROM Words ORDER BY ID DESC LIMIT 29 OFFSET ?',
                (page_classic * 29,))
    recs = cur.fetchall()
    cur.close()

    for instance in WordBox.instances:
        instance.inner_Button.destroy()
        instance.outer_frame.destroy()
        instance.inner_PicFrame.destroy()
        instance.inner_LabelContext.destroy()
        instance.inner_LabelTranslation.destroy()
        instance.inner_LabelWord.destroy()
    WordBox.button_container.clear()
    WordBox.instances.clear()

    create_wordboxes(recs)


def combobox_function(choice):
    global query_state
    global page_classic
    global page_no_contx
    global page_no_pic
    global page_lvl_0, page_lvl_1, page_lvl_2, page_lvl_3, page_lvl_4, page_lvl_5
    if query_state == choice:
        return
    for instance in WordBox.instances:
        instance.inner_Button.destroy()
        instance.outer_frame.destroy()
        instance.inner_PicFrame.destroy()
        instance.inner_LabelContext.destroy()
        instance.inner_LabelTranslation.destroy()
        instance.inner_LabelWord.destroy()
    WordBox.button_container.clear()
    WordBox.instances.clear()

    if choice == 'all words':
        query_state = choice
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
             ID FROM Words ORDER BY ID DESC LIMIT 29 OFFSET ?''', (page_classic * 29,))
        recs = cur.fetchall()
        cur.close()
        create_wordboxes(recs)
    elif choice == 'w/o context':
        query_state = choice
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                     ID FROM Words WHERE Context IS NULL ORDER BY ID DESC LIMIT 29 OFFSET ?''',
                    (page_no_contx * 29,))
        recs = cur.fetchall()
        cur.close()
        create_wordboxes(recs)
    elif choice == 'w/o picture':
        query_state = choice
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                     ID FROM Words WHERE PICLINK IS NULL ORDER BY ID DESC LIMIT 29 OFFSET ?''',
                    (page_no_pic * 29,))
        recs = cur.fetchall()
        cur.close()
        create_wordboxes(recs)
    elif choice == 'lvl 0':
        query_state = choice
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                     ID FROM Words WHERE Status = 0 ORDER BY ID DESC LIMIT 29 OFFSET ?''',
                    (page_lvl_0 * 29,))
        recs = cur.fetchall()
        cur.close()
        create_wordboxes(recs)
    elif choice == 'lvl 1':
        query_state = choice
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                     ID FROM Words WHERE Status = 1 ORDER BY ID DESC LIMIT 29 OFFSET ?''',
                    (page_lvl_1 * 29,))
        recs = cur.fetchall()
        cur.close()
        create_wordboxes(recs)
    elif choice == 'lvl 2':
        query_state = choice
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                     ID FROM Words WHERE Status = 2 ORDER BY ID DESC LIMIT 29 OFFSET ?''',
                    (page_lvl_2 * 29,))
        recs = cur.fetchall()
        cur.close()
        create_wordboxes(recs)
    elif choice == 'lvl 3':
        query_state = choice
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                     ID FROM Words WHERE Status = 3 ORDER BY ID DESC LIMIT 29 OFFSET ?''',
                    (page_lvl_3 * 29,))
        recs = cur.fetchall()
        cur.close()
        create_wordboxes(recs)
    elif choice == 'lvl 4':
        query_state = choice
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                     ID FROM Words WHERE Status = 4 ORDER BY ID DESC LIMIT 29 OFFSET ?''',
                    (page_lvl_4 * 29,))
        recs = cur.fetchall()
        cur.close()
        create_wordboxes(recs)
    elif choice == 'lvl 5':
        query_state = choice
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                     ID FROM Words WHERE Status = 5 ORDER BY ID DESC LIMIT 29 OFFSET ?''',
                    (page_lvl_5 * 29,))
        recs = cur.fetchall()
        cur.close()
        create_wordboxes(recs)
    elif choice == 'random 10':
        query_state = choice
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('''SELECT Word, Translation, Context, PICLINK,
                     ID FROM Words ORDER BY RANDOM() LIMIT 10''')
        recs = cur.fetchall()
        cur.close()
        create_wordboxes(recs)


def optionbutton_menu(word_id):
    global state_menu
    state_menu = 'option menu'
    options_box.configure(state='disabled')

    conn = sqlite3.connect('WordsDB.sqlite')
    cur = conn.cursor()
    cur.execute('''SELECT Word, Translation, Context, Status, PICLINK, ID FROM Words WHERE ID = ?''',
                (word_id,))
    rec = cur.fetchone()
    cur.close()
    for instance in WordBox.instances:
        instance.inner_Button.destroy()
        instance.outer_frame.destroy()
        instance.inner_PicFrame.destroy()
        instance.inner_LabelContext.destroy()
        instance.inner_LabelTranslation.destroy()
        instance.inner_LabelWord.destroy()
    WordBox.button_container.clear()
    WordBox.instances.clear()
    option_frame = customtkinter.CTkFrame(master=root, width=920, height=550,
                                          fg_color='#689da8', border_color='#535756', border_width=2)
    option_frame.place(relx=0.01, rely=0.3)

    option_word_entry = customtkinter.CTkEntry(master=option_frame,
                                               fg_color='#C9D1D8',
                                               text_color='#0B7BDE',
                                               width=600, height=60, font=('', 20),
                                               placeholder_text_color='#2A4177', border_color='#39717D')
    option_word_entry.place(relx=0.01, rely=0.03)
    option_word_entry.insert(0, rec[0])

    option_translation_entry = customtkinter.CTkEntry(master=option_frame,
                                                      fg_color='#C9D1D8',
                                                      text_color='black',
                                                      width=600, height=60, font=('', 20),
                                                      placeholder_text_color='#2A4177', border_color='#39717D')
    option_translation_entry.place(relx=0.01, rely=0.155)
    option_translation_entry.insert(0, rec[1])

    option_context_entry = customtkinter.CTkEntry(master=option_frame,
                                                  fg_color='#908D8B',
                                                  text_color='black',
                                                  width=600, height=60, font=('', 14),
                                                  placeholder_text_color='#2A4177', border_color='#39717D')
    option_context_entry.place(relx=0.01, rely=0.285)
    catch_the_error = rec[2]
    if catch_the_error is None:
        catch_the_error = ''
    option_context_entry.insert(0, catch_the_error)

    pic_path = f'{current_folder}\\pics\\placeholder.jpg'
    if rec[4] is None:
        label_image = customtkinter.CTkImage(
            Image.open(pic_path),
            size=(150, 150))
    else:
        label_image = customtkinter.CTkImage(
            Image.open(rec[4]),
            size=(150, 150))
    inner_picframe = customtkinter.CTkFrame(master=option_frame, fg_color='#48E5E0', width=150, height=150)
    inner_picframe.place(relx=0.675, rely=0.03)
    inner_piclabel = customtkinter.CTkLabel(master=inner_picframe, image=label_image, text='')
    inner_piclabel.pack()

    button_option_changepic = customtkinter.CTkButton(master=option_frame, text='Change pic', hover_color='#2C0776',
                                                      width=130, height=50, command=lambda: changepic(label_image,
                                                                                                      inner_picframe,
                                                                                                      inner_piclabel,
                                                                                                      option_frame),
                                                      font=('Comic Sans MS', 17),
                                                      fg_color='#0C2940', text_color='#08E7D3')
    button_option_changepic.place(relx=0.85, rely=0.14)

    button_option_google_it = customtkinter.CTkButton(master=option_frame, text='Google it', hover_color='#6e240f',
                                                      width=130, height=50,
                                                      font=('Comic Sans MS', 17),
                                                      fg_color='#0c1140', text_color='#08e793',
                                                      command=lambda: google_it_func(option_word_entry))
    button_option_google_it.place(relx=0.85, rely=0.43)

    level_option_number = customtkinter.CTkLabel(master=option_frame, text=f'level {rec[3]}',
                                                 text_color='#597d85', font=('', 50))
    level_option_number.place(relx=0.01, rely=0.45)

    delete_word_button = customtkinter.CTkButton(master=option_frame, text='Delete word',
                                                 width=130, height=50, hover_color='#891A0D',
                                                 font=('Comic Sans MS', 17),
                                                 fg_color='#0C2940', text_color='#08E7D3',
                                                 command=lambda: delete_word_button_func(option_word_entry,
                                                                                         option_translation_entry,
                                                                                         option_context_entry, word_id,
                                                                                         inner_picframe, inner_piclabel,
                                                                                         button_option_changepic,
                                                                                         button_option_savechanges,
                                                                                         option_frame,
                                                                                         level_option_number,
                                                                                         delete_word_button,
                                                                                         button_option_google_it))
    delete_word_button.place(relx=0.85, rely=0.25)

    button_option_savechanges = customtkinter.CTkButton(master=option_frame, text='Main menu',
                                                        width=130, height=50, hover_color='#2C0776',
                                                        font=('Comic Sans MS', 17),
                                                        fg_color='#0C2940', text_color='#08E7D3',
                                                        command=lambda: save_changes_button(option_word_entry,
                                                                                            option_translation_entry,
                                                                                            option_context_entry,
                                                                                            word_id,

                                                                                            inner_picframe,
                                                                                            inner_piclabel,
                                                                                            button_option_changepic,
                                                                                            button_option_savechanges,
                                                                                            option_frame, label_image,
                                                                                            level_option_number,
                                                                                            delete_word_button,
                                                                                            button_option_google_it))

    button_option_savechanges.place(relx=0.85, rely=0.03)


def tabview_func():
    global state_menu
    if state_menu != 'main menu':
        return
    if tabview_box.get() == '1':
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('''SELECT COUNT (Word) FROM Words WHERE Word != ?''', ('',))
        total_words = cur.fetchone()[0]
        cur.execute('''SELECT COUNT (Word) FROM Words WHERE Word != ? AND Context IS NOT NULL''', ('',))
        total_words_no_context = cur.fetchone()[0]
        cur.execute('''SELECT COUNT (Word) FROM Words WHERE Word != ? AND PICLINK IS NOT NULL''', ('',))
        total_words_no_picture = cur.fetchone()[0]
        tab1_label1.configure(text=f'Всего слов: {total_words}')
        tab1_label2.configure(text=f'Есть контекст: {total_words_no_context}')
        tab1_label3.configure(text=f'Есть картинка: {total_words_no_picture}')
        cur.close()
    elif tabview_box.get() == '2':
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('''SELECT COUNT (Status) FROM Words WHERE Status = 0''')
        words_lvl0 = cur.fetchone()[0]
        cur.execute('''SELECT COUNT (Status) FROM Words WHERE Status = 1''')
        words_lvl1 = cur.fetchone()[0]
        cur.execute('''SELECT COUNT (Status) FROM Words WHERE Status = 2''')
        words_lvl2 = cur.fetchone()[0]
        cur.execute('''SELECT COUNT (Status) FROM Words WHERE Status = 3''')
        words_lvl3 = cur.fetchone()[0]
        cur.execute('''SELECT COUNT (Status) FROM Words WHERE Status = 4''')
        words_lvl4 = cur.fetchone()[0]
        cur.execute('''SELECT COUNT (Status) FROM Words WHERE Status = 5''')
        words_lvl5 = cur.fetchone()[0]
        tab2_label2.configure(text=f'0:  {words_lvl0}')
        tab2_label3.configure(text=f'1:  {words_lvl1}')
        tab2_label4.configure(text=f'2:  {words_lvl2}')
        tab2_label5.configure(text=f'3:  {words_lvl3}')
        tab2_label6.configure(text=f'4:  {words_lvl4}')
        tab2_label7.configure(text=f'5:  {words_lvl5}')
        cur.close()
    elif tabview_box.get() == '4':
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('''SELECT quizcount FROM Quiz''')
        quiz_best_result = cur.fetchone()[0]
        tab4_label1.configure(text=f'Макс. слов подряд: {quiz_best_result}')
        cur.close()


def delete_unused_files_func():
    global state_menu, current_folder
    pics_folder = current_folder + '\\pics'
    if find_words_entry.get() != 'del' or state_menu != 'main menu':
        return
    conn = sqlite3.connect('WordsDB.sqlite')
    cur = conn.cursor()
    cur.execute('''SELECT PICLINK FROM Words WHERE PICLINK IS NOT NULL''')
    all_piclinks = cur.fetchall()
    cur.close()
    all_files_db = [i[0].split('\\')[-1] for i in all_piclinks] + ['placeholder.jpg']
    all_files = os.listdir(pics_folder)
    for i in all_files:
        if i not in all_files_db:
            os.remove(pics_folder + f'\\{i}')


def quiz_transform_word(wordfdb_tuple):
    text = wordfdb_tuple[0]
    translation = wordfdb_tuple[1]
    context = wordfdb_tuple[2]
    pic_link = wordfdb_tuple[3]
    instance_id = wordfdb_tuple[4]
    text_fontsz = 17
    transl_fontsz = 17
    context_fontsz = 14
    if len(text) > 42:
        text_fontsz = 12
        if len(text) > 80:
            needed_space_char_pos = text[:80].rfind(' ')
            text = list(text)
            text[needed_space_char_pos] = '\n'
            text = ''.join(text)
    if len(translation) > 42:
        transl_fontsz = 12
        if len(translation) > 80:
            needed_space_char_pos = translation[:80].rfind(' ')
            translation = list(translation)
            translation[needed_space_char_pos] = '\n'
            translation = ''.join(translation)
    if context is None:
        return text, text_fontsz, translation, transl_fontsz, context, context_fontsz, pic_link, instance_id
    if len(context) > 74:
        needed_space_char_pos = context[:74].rfind(' ')
        context = list(context)
        context[needed_space_char_pos] = '\n'
        context = ''.join(context)
        if len(context) > 165:
            needed_space_char_pos = context[:165].rfind(' ')
            context = list(context)
            context[needed_space_char_pos] = '\n'
            context = ''.join(context)
        return text, text_fontsz, translation, transl_fontsz, context, context_fontsz, pic_link, instance_id
    else:
        return text, text_fontsz, translation, transl_fontsz, context, context_fontsz, pic_link, instance_id


def set_browserpath_func():
    browser_path = filedialog.askopenfilename()
    if browser_path == '':
        return
    if not browser_path.split('.')[-1] == 'exe':
        return
    conn = sqlite3.connect('WordsDB.sqlite')
    cur = conn.cursor()
    cur.execute('''UPDATE Quiz SET browserpath = ?''', (browser_path,))
    conn.commit()
    cur.close()


def reset_stats():
    if find_words_entry.get() != 'reset' or state_menu != 'main menu':
        return
    conn = sqlite3.connect('WordsDB.sqlite')
    cur = conn.cursor()
    cur.execute('UPDATE Words SET Status = 0')
    cur.execute('UPDATE Quiz SET quizcount = 0')
    conn.commit()
    cur.close()


def google_it_func(option_word_entry):
    place_hd_content = option_word_entry.cget('placeholder_text')
    entry_content = option_word_entry.get()
    if place_hd_content == '' and entry_content == '':
        return
    conn = sqlite3.connect('WordsDB.sqlite')
    cur = conn.cursor()
    cur.execute('''SELECT browserpath FROM Quiz''')
    browser_path = cur.fetchone()[0]
    if browser_path is None:
        cur.close()
        return
    cur.close()
    if entry_content != '' and place_hd_content != '':
        query = entry_content + ' meaning'
        search_url = f'https://www.google.com/search?q={query}'
        try:
            webbrowser.register('chrome', None, webbrowser.BackgroundBrowser(browser_path))
            webbrowser.get('chrome').open(search_url)
        except:
            return
    elif entry_content != '' and place_hd_content == '':
        query = entry_content + ' meaning'
        search_url = f'https://www.google.com/search?q={query}'
        try:
            webbrowser.register('chrome', None, webbrowser.BackgroundBrowser(browser_path))
            webbrowser.get('chrome').open(search_url)
        except:
            return
    elif entry_content == '' and place_hd_content != '':
        query = place_hd_content + ' meaning'
        search_url = f'https://www.google.com/search?q={query}'
        try:
            webbrowser.register('chrome', None, webbrowser.BackgroundBrowser(browser_path))
            webbrowser.get('chrome').open(search_url)
        except:
            return


def new_window():
    quiz_window = customtkinter.CTkToplevel(master=root, fg_color='#D3FFCF')
    quiz_window.resizable(width=False, height=False)
    quiz_window.title('Quiz window')
    quiz_window.geometry('850x700')

    tab4_button1.configure(state='disabled')

    def get_the_answer(quid_id, translation_id, button_number, quiz_translationlabel1, quiz_translationlabel2,
                       quiz_translationlabel3, quiz_translationlabel4, quiz_translationlabel5, all_ids,
                       quiz_button1, quiz_button2, quiz_button3, quiz_button4, quiz_button5, to_be_picture_label):
        global correct_answers_inarow_count
        button_next.configure(state='normal')
        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()
        cur.execute('''SELECT Context FROM Words WHERE ID = ?''', (quid_id, ))
        context = cur.fetchone()[0]
        cur.execute('''SELECT PICLINK FROM Words WHERE ID = ?''', (quid_id, ))
        pic_path = cur.fetchone()[0]
        if pic_path is None:
            pic_path = f'{current_folder}\\pics\\placeholder.jpg'

        to_be_picture_label.destroy()
        pic_image = customtkinter.CTkImage(Image.open(pic_path), size=(150, 150))
        to_be_picture_label = customtkinter.CTkLabel(master=quiz_window, width=150, height=150, fg_color='#b0f1f5',
                                                     text='', image=pic_image)
        to_be_picture_label.place(relx=0.65, rely=0.05)

        if context is not None:
            if len(context) > 74:
                needed_space_char_pos = context[:74].rfind(' ')
                context = list(context)
                context[needed_space_char_pos] = '\n'
                context = ''.join(context)
                if len(context) > 165:
                    needed_space_char_pos = context[:165].rfind(' ')
                    context = list(context)
                    context[needed_space_char_pos] = '\n'
                    context = ''.join(context)
            quiz_context_label.configure(text=context)

        if quid_id == translation_id:
            correct_answers_inarow_count += 1
            correct_answers_row_lb2.configure(text=correct_answers_inarow_count)

            cur.execute('''SELECT quizcount FROM Quiz''')
            quiz_count_max = cur.fetchone()[0]
            if correct_answers_inarow_count > quiz_count_max:
                cur.execute('''UPDATE Quiz SET quizcount = ?''', (correct_answers_inarow_count,))
                conn.commit()
            cur.execute('''SELECT Status FROM Words WHERE ID = ?''', (quid_id,))
            word_lvl = cur.fetchone()[0]
            if word_lvl < 5:
                cur.execute('''UPDATE Words SET Status = Status + 1 WHERE ID = ?''', (quid_id,))
            conn.commit()
            cur.close()

            quiz_button1.configure(state='disabled')
            quiz_button2.configure(state='disabled')
            quiz_button3.configure(state='disabled')
            quiz_button4.configure(state='disabled')
            quiz_button5.configure(state='disabled')
            if button_number == 1:
                quiz_translationlabel1.configure(fg_color='#40d530')
                quiz_button1.configure(state='disabled', text='✔', fg_color='#40d530')
            elif button_number == 2:
                quiz_translationlabel2.configure(fg_color='#40d530')
                quiz_button2.configure(state='disabled', text='✔', fg_color='#40d530')
            elif button_number == 3:
                quiz_translationlabel3.configure(fg_color='#40d530')
                quiz_button3.configure(state='disabled', text='✔', fg_color='#40d530')
            elif button_number == 4:
                quiz_translationlabel4.configure(fg_color='#40d530')
                quiz_button4.configure(state='disabled', text='✔', fg_color='#40d530')
            elif button_number == 5:
                quiz_translationlabel5.configure(fg_color='#40d530')
                quiz_button5.configure(state='disabled', text='✔', fg_color='#40d530')
        else:
            correct_answers_inarow_count = 0
            correct_answers_row_lb2.configure(text=correct_answers_inarow_count)

            quiz_button1.configure(state='disabled')
            quiz_button2.configure(state='disabled')
            quiz_button3.configure(state='disabled')
            quiz_button4.configure(state='disabled')
            quiz_button5.configure(state='disabled')
            for num, val in enumerate(all_ids):
                if num == 0 and val == quid_id:
                    quiz_translationlabel1.configure(fg_color='#40d530')
                elif num == 1 and val == quid_id:
                    quiz_translationlabel2.configure(fg_color='#40d530')
                elif num == 2 and val == quid_id:
                    quiz_translationlabel3.configure(fg_color='#40d530')
                elif num == 3 and val == quid_id:
                    quiz_translationlabel4.configure(fg_color='#40d530')
                elif num == 4 and val == quid_id:
                    quiz_translationlabel5.configure(fg_color='#40d530')
            if button_number == 1:
                quiz_translationlabel1.configure(fg_color='#a41914')
                quiz_button1.configure(state='disabled', text='✖', fg_color='#a41914')
            elif button_number == 2:
                quiz_translationlabel2.configure(fg_color='#a41914')
                quiz_button2.configure(state='disabled', text='✖', fg_color='#a41914')
            elif button_number == 3:
                quiz_translationlabel3.configure(fg_color='#a41914')
                quiz_button3.configure(state='disabled', text='✖', fg_color='#a41914')
            elif button_number == 4:
                quiz_translationlabel4.configure(fg_color='#a41914')
                quiz_button4.configure(state='disabled', text='✖', fg_color='#a41914')
            elif button_number == 5:
                quiz_translationlabel5.configure(fg_color='#a41914')
                quiz_button5.configure(state='disabled', text='✖', fg_color='#a41914')

    def create_widgets():
        global quiz_widgets_container

        placeholder_path = f'{current_folder}\\pics\\placeholder.jpg'
        temp_list = []

        conn = sqlite3.connect('WordsDB.sqlite')
        cur = conn.cursor()

        cur.execute('''SELECT ID FROM Words WHERE Status < 5 ORDER BY RANDOM() LIMIT 1''')
        mainword_id = cur.fetchone()[0]
        cur.execute('''SELECT Word, Translation, Context, PICLINK, ID FROM Words WHERE ID = ?''', (mainword_id,))
        mainword_tuple = (cur.fetchone())
        mainword_tuple = quiz_transform_word(mainword_tuple)
        temp_list.append(mainword_tuple)

        cur.execute('''SELECT ID FROM Words WHERE ID != ? ORDER BY RANDOM() LIMIT 1''', (mainword_id,))
        quiz_translationlabel1_id = cur.fetchone()[0]
        cur.execute('''SELECT Word, Translation, Context, PICLINK, ID FROM Words WHERE ID = ?''',
                    (quiz_translationlabel1_id,))
        quiz_translationlabel1_tuple = quiz_transform_word(cur.fetchone())
        temp_list.append(quiz_translationlabel1_tuple)

        cur.execute('''SELECT ID FROM Words WHERE ID != ?
         AND ID != ? ORDER BY RANDOM() LIMIT 1''', (mainword_id, quiz_translationlabel1_id))
        quiz_translationlabel2_id = cur.fetchone()[0]
        cur.execute('''SELECT Word, Translation, Context, PICLINK, ID FROM Words WHERE ID = ?''',
                    (quiz_translationlabel2_id,))
        quiz_translationlabel2_tuple = quiz_transform_word(cur.fetchone())
        temp_list.append(quiz_translationlabel2_tuple)

        cur.execute('''SELECT ID FROM Words WHERE ID != ?
                 AND ID != ? AND ID != ? ORDER BY RANDOM() LIMIT 1''', (mainword_id,
                                                                        quiz_translationlabel1_id,
                                                                        quiz_translationlabel2_id))
        quiz_translationlabel3_id = cur.fetchone()[0]
        cur.execute('''SELECT Word, Translation, Context, PICLINK, ID FROM Words WHERE ID = ?''',
                    (quiz_translationlabel3_id,))
        quiz_translationlabel3_tuple = quiz_transform_word(cur.fetchone())
        temp_list.append(quiz_translationlabel3_tuple)

        cur.execute('''SELECT ID FROM Words WHERE ID != ?
                         AND ID != ? AND ID != ?
                          AND ID != ? ORDER BY RANDOM() LIMIT 1''', (mainword_id,
                                                                               quiz_translationlabel1_id,
                                                                               quiz_translationlabel2_id,
                                                                               quiz_translationlabel3_id))
        quiz_translationlabel4_id = cur.fetchone()[0]
        cur.execute('''SELECT Word, Translation, Context, PICLINK, ID FROM Words WHERE ID = ?''',
                    (quiz_translationlabel4_id,))
        quiz_translationlabel4_tuple = quiz_transform_word(cur.fetchone())
        temp_list.append(quiz_translationlabel4_tuple)
        cur.close()
        quiz_mainwordlabel = customtkinter.CTkLabel(master=quiz_window,
                                                    text=mainword_tuple[0],
                                                    fg_color='#C9D1D8',
                                                    text_color='#0B7BDE',
                                                    font=('Arial Black', mainword_tuple[1]),
                                                    width=500, height=50, anchor='nw', compound='left',
                                                    justify='left')
        quiz_mainwordlabel.place(relx=0.05, rely=0.05)
        quiz_widgets_container.append(quiz_mainwordlabel)

        l1 = random.choice(temp_list)
        temp_list.remove(l1)
        quiz_translationlabel1 = customtkinter.CTkLabel(master=quiz_window,
                                                        text=l1[2],
                                                        fg_color='#C9D1D8',
                                                        text_color='black',
                                                        font=('Yu Gothic UI Semibold', l1[3]),
                                                        width=500, height=50, anchor='nw', compound='left',
                                                        justify='left')
        quiz_translationlabel1.place(relx=0.05, rely=0.35)
        quiz_widgets_container.append(quiz_translationlabel1)
        l2 = random.choice(temp_list)
        temp_list.remove(l2)
        quiz_translationlabel2 = customtkinter.CTkLabel(master=quiz_window,
                                                        text=l2[2],
                                                        fg_color='#C9D1D8',
                                                        text_color='black',
                                                        font=('Yu Gothic UI Semibold', l2[3]),
                                                        width=500, height=50, anchor='nw', compound='left',
                                                        justify='left')
        quiz_translationlabel2.place(relx=0.05, rely=0.45)
        quiz_widgets_container.append(quiz_translationlabel2)
        l3 = random.choice(temp_list)
        temp_list.remove(l3)
        quiz_translationlabel3 = customtkinter.CTkLabel(master=quiz_window,
                                                        text=l3[2],
                                                        fg_color='#C9D1D8',
                                                        text_color='black',
                                                        font=('Yu Gothic UI Semibold', l3[3]),
                                                        width=500, height=50, anchor='nw', compound='left',
                                                        justify='left')
        quiz_translationlabel3.place(relx=0.05, rely=0.55)
        quiz_widgets_container.append(quiz_translationlabel3)
        l4 = random.choice(temp_list)
        temp_list.remove(l4)
        quiz_translationlabel4 = customtkinter.CTkLabel(master=quiz_window,
                                                        text=l4[2],
                                                        fg_color='#C9D1D8',
                                                        text_color='black',
                                                        font=('Yu Gothic UI Semibold', l4[3]),
                                                        width=500, height=50, anchor='nw', compound='left',
                                                        justify='left')
        quiz_translationlabel4.place(relx=0.05, rely=0.65)
        quiz_widgets_container.append(quiz_translationlabel4)
        l5 = temp_list[0]
        quiz_translationlabel5 = customtkinter.CTkLabel(master=quiz_window,
                                                        text=l5[2],
                                                        fg_color='#C9D1D8',
                                                        text_color='black',
                                                        font=('Yu Gothic UI Semibold', l5[3]),
                                                        width=500, height=50, anchor='nw', compound='left',
                                                        justify='left')
        quiz_translationlabel5.place(relx=0.05, rely=0.75)
        quiz_widgets_container.append(quiz_translationlabel5)
        all_ids = [l1[7], l2[7], l3[7], l4[7], l5[7]]

        quiz_button1 = customtkinter.CTkButton(master=quiz_window, width=50, height=50, text='O',
                                               font=('', 20), fg_color='#BEC6CC', hover_color='#FFA60B',
                                               state='normal', command=lambda: get_the_answer(mainword_id,
                                                                                              l1[7], 1,
                                                                                              quiz_translationlabel1,
                                                                                              quiz_translationlabel2,
                                                                                              quiz_translationlabel3,
                                                                                              quiz_translationlabel4,
                                                                                              quiz_translationlabel5,
                                                                                              all_ids, quiz_button1,
                                                                                              quiz_button2,
                                                                                              quiz_button3,
                                                                                              quiz_button4,
                                                                                              quiz_button5,
                                                                                              to_be_picture_label))
        quiz_button1.place(relx=0.64, rely=0.35)
        quiz_widgets_container.append(quiz_button1)
        quiz_button2 = customtkinter.CTkButton(master=quiz_window, width=50, height=50, text='O',
                                               font=('', 20), fg_color='#BEC6CC', hover_color='#FFA60B',
                                               state='normal', command=lambda: get_the_answer(mainword_id,
                                                                                              l2[7], 2,
                                                                                              quiz_translationlabel1,
                                                                                              quiz_translationlabel2,
                                                                                              quiz_translationlabel3,
                                                                                              quiz_translationlabel4,
                                                                                              quiz_translationlabel5,
                                                                                              all_ids, quiz_button1,
                                                                                              quiz_button2,
                                                                                              quiz_button3,
                                                                                              quiz_button4,
                                                                                              quiz_button5,
                                                                                              to_be_picture_label
                                                                                              ))
        quiz_button2.place(relx=0.64, rely=0.45)
        quiz_widgets_container.append(quiz_button2)
        quiz_button3 = customtkinter.CTkButton(master=quiz_window, width=50, height=50, text='O',
                                               font=('', 20), fg_color='#BEC6CC', hover_color='#FFA60B',
                                               state='normal', command=lambda: get_the_answer(mainword_id,
                                                                                              l3[7], 3,
                                                                                              quiz_translationlabel1,
                                                                                              quiz_translationlabel2,
                                                                                              quiz_translationlabel3,
                                                                                              quiz_translationlabel4,
                                                                                              quiz_translationlabel5,
                                                                                              all_ids, quiz_button1,
                                                                                              quiz_button2,
                                                                                              quiz_button3,
                                                                                              quiz_button4,
                                                                                              quiz_button5,
                                                                                              to_be_picture_label
                                                                                              ))
        quiz_button3.place(relx=0.64, rely=0.55)
        quiz_widgets_container.append(quiz_button3)
        quiz_button4 = customtkinter.CTkButton(master=quiz_window, width=50, height=50, text='O',
                                               font=('', 20), fg_color='#BEC6CC', hover_color='#FFA60B',
                                               state='normal', command=lambda: get_the_answer(mainword_id,
                                                                                              l4[7], 4,
                                                                                              quiz_translationlabel1,
                                                                                              quiz_translationlabel2,
                                                                                              quiz_translationlabel3,
                                                                                              quiz_translationlabel4,
                                                                                              quiz_translationlabel5,
                                                                                              all_ids, quiz_button1,
                                                                                              quiz_button2,
                                                                                              quiz_button3,
                                                                                              quiz_button4,
                                                                                              quiz_button5,
                                                                                              to_be_picture_label
                                                                                              ))
        quiz_button4.place(relx=0.64, rely=0.65)
        quiz_widgets_container.append(quiz_button4)
        quiz_button5 = customtkinter.CTkButton(master=quiz_window, width=50, height=50, text='O',
                                               font=('', 20), fg_color='#BEC6CC', hover_color='#FFA60B',
                                               state='normal', command=lambda: get_the_answer(mainword_id,
                                                                                              l5[7], 5,
                                                                                              quiz_translationlabel1,
                                                                                              quiz_translationlabel2,
                                                                                              quiz_translationlabel3,
                                                                                              quiz_translationlabel4,
                                                                                              quiz_translationlabel5,
                                                                                              all_ids, quiz_button1,
                                                                                              quiz_button2,
                                                                                              quiz_button3,
                                                                                              quiz_button4,
                                                                                              quiz_button5,
                                                                                              to_be_picture_label
                                                                                              ))
        quiz_button5.place(relx=0.64, rely=0.75)
        quiz_widgets_container.append(quiz_button5)
        to_be_picture_image = customtkinter.CTkImage(Image.open(placeholder_path), size=(150, 150))
        to_be_picture_label = customtkinter.CTkLabel(master=quiz_window, width=150, height=150, fg_color='#b0f1f5',
                                                     text='', image=to_be_picture_image)
        to_be_picture_label.place(relx=0.65, rely=0.05)
        quiz_widgets_container.append(to_be_picture_label)

    def quit_quiz():
        global correct_answers_inarow_count
        correct_answers_inarow_count = 0
        quiz_window.destroy()
        tab4_button1.configure(state='normal')

    def next_button_func():
        global quiz_widgets_container
        button_next.configure(state='disabled')
        quiz_context_label.configure(text='')
        for i in quiz_widgets_container:
            i.destroy()
        quiz_widgets_container.clear()
        create_widgets()

    button_next = customtkinter.CTkButton(master=quiz_window, width=100, height=40, text='Next',
                                          corner_radius=5, font=('Comic Sans MS', 16), border_color='#31C50D',
                                          fg_color='#2C0776', hover_color='#E5611F',
                                          command=next_button_func, state='disabled')
    button_next.place(relx=0.85, rely=0.05)

    quit_button = customtkinter.CTkButton(master=quiz_window, width=60, height=40, text='Finish',
                                          corner_radius=5, font=('Comic Sans MS', 16), border_color='#31C50D',
                                          fg_color='#0C2940', hover_color='#2C0776', text_color='#08E7D3',
                                          command=quit_quiz)
    quit_button.place(relx=0.85, rely=0.15)
    choose_the_answer = customtkinter.CTkLabel(master=quiz_window, text='Choose the right answer',
                                               font=('Yu Gothic UI Semibold', 20), text_color='black')
    choose_the_answer.place(relx=0.2, rely=0.29)

    correct_answers_row_lb1 = customtkinter.CTkLabel(master=quiz_window, text='Correct answers in a row',
                                                     font=('Yu Gothic UI Semibold', 18), text_color='black')
    correct_answers_row_lb1.place(relx=0.73, rely=0.29)

    correct_answers_row_lb2 = customtkinter.CTkLabel(master=quiz_window, text='0',
                                                     font=('Yu Gothic UI Semibold', 45), text_color='black')
    correct_answers_row_lb2.place(relx=0.83, rely=0.34)

    quiz_context_label = customtkinter.CTkLabel(master=quiz_window,
                                                text='',
                                                fg_color='#D3FFCF',
                                                text_color='black',
                                                font=('Dubai', 14),
                                                width=500, height=80, anchor='nw', compound='left',
                                                justify='left')
    quiz_context_label.place(relx=0.05, rely=0.15)

    create_widgets()


switch_var = customtkinter.StringVar(value="off")
switch = customtkinter.CTkSwitch(master=root, text='', command=switcher,
                                 variable=switch_var, onvalue="on", offvalue="off",
                                 progress_color='#E5611F', button_hover_color='#40035D',
                                 button_color='#041C02', fg_color='#817A7A')
switch.place(relx=0.89, rely=0.26)

scroll_frame = customtkinter.CTkScrollableFrame(master=root, width=900, height=600, fg_color='#D3FFCF',
                                                border_color='#3AEA0B', scrollbar_button_hover_color='#40035D',
                                                scrollbar_button_color='#041C02')
scroll_frame.place(relx=0.01, rely=0.29)

left_button = customtkinter.CTkButton(master=root, text='<<', command=lefttbutton, width=75, height=30,
                                      corner_radius=10, fg_color='#2C0776', hover_color='#E5611F',
                                      font=('Comic Sans MS', 20))
left_button.place(relx=0.5, rely=0.25)
right_button = customtkinter.CTkButton(master=root, text='>>', command=rightbutton, width=75, height=30,
                                       corner_radius=10, fg_color='#2C0776', hover_color='#E5611F',
                                       font=('Comic Sans MS', 20))
right_button.place(relx=0.59, rely=0.25)

find_words_entry = customtkinter.CTkEntry(master=root, width=300, height=35, fg_color='#AFC6BF',
                                          placeholder_text='find words', placeholder_text_color='#806060',
                                          font=('Yu Gothic UI Semibold', 16), text_color='black')
find_words_entry.place(relx=0.042, rely=0.25)

find_words_button = customtkinter.CTkButton(master=root, width=65, height=35, corner_radius=5, text='find',
                                            font=('Comic Sans MS', 16), border_color='#31C50D',
                                            fg_color='#0C2940', hover_color='#2C0776', text_color='#08E7D3',
                                            command=find_word_button)
find_words_button.place(relx=0.37, rely=0.25)

add_instance_button = customtkinter.CTkButton(master=root, width=65, height=35, corner_radius=5, text='add instance',
                                              font=('Comic Sans MS', 16), border_color='#31C50D',
                                              fg_color='#0C2940', hover_color='#2C0776', text_color='#08E7D3',
                                              command=add_instance)
add_instance_button.place(relx=0.725, rely=0.2)

del_unused_files = customtkinter.CTkButton(master=root, width=65, height=35, corner_radius=5,
                                           text='delete unused files',
                                           font=('Comic Sans MS', 16), border_color='#31C50D',
                                           fg_color='#0C2940', hover_color='#891A0D', text_color='#08E7D3',
                                           command=delete_unused_files_func)
del_unused_files.place(relx=0.725, rely=0.25)

options_box = customtkinter.CTkComboBox(master=root, width=135, height=35,
                                        values=['all words', 'w/o context', 'w/o picture', 'lvl 0', 'lvl 1',
                                                'lvl 2', 'lvl 3', 'lvl 4', 'lvl 5', 'random 10'],
                                        text_color='#08E7D3', fg_color='#0C2940', font=('Comic Sans MS', 16),
                                        button_color='#0C2940', dropdown_fg_color='#0C2940',
                                        dropdown_text_color='#08E7D3', dropdown_font=('Comic Sans MS', 16),
                                        border_color='#0C2940', dropdown_hover_color='#2C0776',
                                        button_hover_color='#360A8E', state='normal', command=combobox_function)
options_box.place(relx=0.725, rely=0.04)

tabview_box = customtkinter.CTkTabview(master=root, width=300, height=150, fg_color='#b9d5b6', text_color='#08E7D3',
                                       segmented_button_fg_color='#0C2940', segmented_button_selected_color='#360A8E',
                                       segmented_button_unselected_color='#0C2940',
                                       segmented_button_selected_hover_color='#360A8E',
                                       segmented_button_unselected_hover_color='#E5611F',
                                       command=tabview_func)
tabview_box.place(relx=0.04, rely=0.04)

tab_1 = tabview_box.add('1')
tab_2 = tabview_box.add('2')
tab_3 = tabview_box.add('3')
tab_4 = tabview_box.add('4')
tab_5 = tabview_box.add('5')

conn = sqlite3.connect('WordsDB.sqlite')
cur = conn.cursor()

cur.execute('''SELECT COUNT (Word) FROM Words WHERE Word != ?''', ('', ))
total_words = cur.fetchone()[0]
cur.execute('''SELECT COUNT (Word) FROM Words WHERE Word != ? AND Context IS NOT NULL''', ('', ))
total_words_no_context = cur.fetchone()[0]
cur.execute('''SELECT COUNT (Word) FROM Words WHERE Word != ? AND PICLINK IS NOT NULL''', ('', ))
total_words_no_picture = cur.fetchone()[0]

cur.execute('''SELECT COUNT (Status) FROM Words WHERE Status = 0''')
words_lvl0 = cur.fetchone()[0]
cur.execute('''SELECT COUNT (Status) FROM Words WHERE Status = 1''')
words_lvl1 = cur.fetchone()[0]
cur.execute('''SELECT COUNT (Status) FROM Words WHERE Status = 2''')
words_lvl2 = cur.fetchone()[0]
cur.execute('''SELECT COUNT (Status) FROM Words WHERE Status = 3''')
words_lvl3 = cur.fetchone()[0]
cur.execute('''SELECT COUNT (Status) FROM Words WHERE Status = 4''')
words_lvl4 = cur.fetchone()[0]
cur.execute('''SELECT COUNT (Status) FROM Words WHERE Status = 5''')
words_lvl5 = cur.fetchone()[0]

cur.close()

tab1_label1 = customtkinter.CTkLabel(master=tab_1, text=f'Всего слов: {total_words}',
                                     font=('Times New Roman Baltic', 21), text_color='black')
tab1_label1.place(relx=0.04, rely=0.035)
tab1_label2 = customtkinter.CTkLabel(master=tab_1, text=f'Есть контекст: {total_words_no_context}',
                                     font=('Times New Roman Baltic', 17), text_color='black')
tab1_label2.place(relx=0.04, rely=0.33)
tab1_label3 = customtkinter.CTkLabel(master=tab_1, text=f'Есть картинка: {total_words_no_picture}',
                                     font=('Times New Roman Baltic', 17), text_color='black')
tab1_label3.place(relx=0.04, rely=0.585)

tab2_label1 = customtkinter.CTkLabel(master=tab_2, text='Количество слов по уровням', font=('Comic Sans MS', 16),
                                     text_color='black')
tab2_label1.place(relx=0.04, rely=0.035)
tab2_label2 = customtkinter.CTkLabel(master=tab_2, text=f'0:  {words_lvl0}', font=('Comic Sans MS', 16),
                                     text_color='black')
tab2_label2.place(relx=0.04, rely=0.335)
tab2_label3 = customtkinter.CTkLabel(master=tab_2, text=f'1:  {words_lvl1}', font=('Comic Sans MS', 16),
                                     text_color='black')
tab2_label3.place(relx=0.38, rely=0.335)
tab2_label4 = customtkinter.CTkLabel(master=tab_2, text=f'2:  {words_lvl2}', font=('Comic Sans MS', 16),
                                     text_color='black')
tab2_label4.place(relx=0.68, rely=0.335)
tab2_label5 = customtkinter.CTkLabel(master=tab_2, text=f'3:  {words_lvl3}', font=('Comic Sans MS', 16),
                                     text_color='black')
tab2_label5.place(relx=0.04, rely=0.635)
tab2_label6 = customtkinter.CTkLabel(master=tab_2, text=f'4:  {words_lvl4}', font=('Comic Sans MS', 16),
                                     text_color='black')
tab2_label6.place(relx=0.38, rely=0.635)
tab2_label7 = customtkinter.CTkLabel(master=tab_2, text=f'5:  {words_lvl5}', font=('Comic Sans MS', 16),
                                     text_color='black')
tab2_label7.place(relx=0.68, rely=0.635)

tab3_label1 = customtkinter.CTkTextbox(master=tab_3, width=280, height=100, fg_color='#b9d5b6',
                                       font=('Times New Roman Baltic', 15), text_color='black')
tab3_label1.place(relx=0.025, rely=0.035)
about_the_program_textbox_str = ('1. The amount of characters in the\nword and translation boxes should be\nless than'
                                 ' 115.\n2. The amount of characters in the\ncontext box should be less than 220.\n'
                                 '3. In order to delete either an instance\nor all unused pictures, the find words\n'
                                 'box should contain \'del\'.\n4. In order to reset stats, the find words\nbox '
                                 'should contain \'reset\'.')
tab3_label1.insert(0.0, about_the_program_textbox_str)

tab4_button1 = customtkinter.CTkButton(master=tab_4, width=60, height=40, text='Word Quiz',
                                       corner_radius=6, font=('Comic Sans MS', 16), border_color='#b9d5b6',
                                       fg_color='#0C2940', hover_color='#2C0776', text_color='#08E7D3', border_width=2,
                                       command=new_window)
tab4_button1.place(relx=0.05, rely=0.11)

tab4_label1 = customtkinter.CTkLabel(master=tab_4, text='Макс. слов подряд: 0', text_color='black',
                                     font=('Comic Sans MS', 17), fg_color='#b9d5b6')
tab4_label1.place(relx=0.05, rely=0.55)

tab5_button1 = customtkinter.CTkButton(master=tab_5, width=60, height=40, text='Set browser',
                                       corner_radius=6, font=('Comic Sans MS', 16), border_color='#b9d5b6',
                                       fg_color='#0C2940', hover_color='#430981', text_color='#08E7D3', border_width=2,
                                       state='disabled', command=set_browserpath_func)
tab5_button1.place(relx=0.05, rely=0.55)

tab5_button2 = customtkinter.CTkButton(master=tab_5, width=60, height=40, text='Reset stats',
                                       corner_radius=6, font=('Comic Sans MS', 16), border_color='#b9d5b6',
                                       fg_color='#0C2940', hover_color='#430981', text_color='#08E7D3', border_width=2,
                                       state='disabled', command=reset_stats)
tab5_button2.place(relx=0.05, rely=0.15)


start_program()
root.mainloop()
