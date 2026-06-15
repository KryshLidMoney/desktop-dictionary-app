# desktop-dictionary-app
An out-of-the-box Python desktop application for personalized vocabulary learning, built with CustomTkinter and SQLite.

# Desktop Dictionary & Language Learning App

An out-of-the-box desktop application designed for building a personalized vocabulary database and accelerating language acquisition through contextual and visual learning.

## The Philosophy Behind the Project
Unlike traditional digital dictionaries with pre-built word lists, this application requires users to manually input their own words, translations, examples, and images. The manual curation process (searching for the right translation, finding a relevant context, and choosing a visual anchor) is an essential cognitive step that significantly improves long-term memory retention.

## Key Features
- **Production-Ready Visuals**: Comes with a pre-loaded demonstration database containing **6,000+ words** and **700+ customized image anchors** to showcase the application's scalability and prove long-term, real-world utility by the developer.
- **Smart Data Initialization**: The architecture automatically detects infrastructure state and creates a clean, local SQLite database skeleton upon first launch if no database is present.
- **Robust Exception Handling**: Media rendering pipelines encapsulate missing assets using an automated redirect to a native `placeholder.jpg`.
- **Integrated Browser Hook**: Features a "Google It" widget. Users can map their local browser via the `Set Browser` button (pointing to `chrome.exe`) to instantly research unfamiliar words online.
- **Interactive Quiz Module**: A built-in testing system that leverages the stored database to drill vocabulary and reinforce retention.
- **SQL Security**: All transactional queries use placeholder parameters (`?`) to mitigate SQL-injection vulnerabilities.
- **Performance Optimization**: Implements SQL pagination (`LIMIT` and `OFFSET`) to fetch data in smooth blocks of 29 items, preventing UI freezes.
- **Language Scope**: Currently optimized strictly as an English-Russian dictionary. Architecture for multi-language dictionary scaling is planned for future releases.
- **Gamified Retention**: Includes an interactive Quiz module with persistent streak tracking (developer's personal testing record stands at an uninterrupted **212-word streak**).


## Tech Stack & Dependencies
- **Language**: Python 3.12+
- **Core GUI Framework**: `customtkinter` (Modern UI wrapper for Tkinter)
- **Image Processing**: `Pillow` (PIL)
- **Database Engine**: `sqlite3` (Built-in)

The project relies strictly on a single external ecosystem: `customtkinter`. All other modules (`webbrowser`, `sqlite3`, `shutil`, `re`, `os`, `time`) are part of the Python Standard Library.

## System Requirements & Deployment
The interface layout is strictly hardcoded and optimized for large desktop monitors (**24" inch diagonal or higher, 1920x1080 resolution**). It is not recommended for standard compact laptop screens (under 17" inches) as the widgets require substantial physical screen estate to render correctly.


### To Run the Clean Version:
1. Download the pre-compiled `Dictionary.exe` from the **Releases** section on the right side of this repository page.
2. Ensure the `pics/placeholder.jpg` structure is preserved next to the executable.
3. Launch `Dictionary.exe` (a clean database will generate automatically).

### To Test with the 6,000+ Word Demo Database:
1. Unzip pics.zip archive of the `demo_user_data/` folder.
1. Copy the `WordsDB.sqlite` and `pics/` directory.
2. Paste `WordsDB.sqlite` and the populated `pics/` directory directly into the root folder next to the `Dictionary.exe`.
3. Launch the application to browse the massive, real-world data set.
