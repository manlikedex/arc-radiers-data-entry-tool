# ⚙️ Arc Raiders Data Entry Suite  
![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![License](https://img.shields.io/badge/License-MIT-green)
![UI](https://img.shields.io/badge/UI-TTKBootstrap-darkviolet)
![Platform](https://img.shields.io/badge/Platform-Windows%20|%20macOS%20|%20Linux-lightgrey)

> **An open-source desktop suite for organizing and managing Arc Raiders game data**  
> Designed for community contributors, wiki editors, and developers who want a fast way to maintain structured item data in JSON format.

---

## 🧭 Overview

The **Arc Raiders Data Entry Suite** is a desktop application built to streamline data collection and management for the game **[Arc Raiders](https://arcraiders.com/)**.  
It provides a modern dark UI for creating, editing, and exporting gameplay data — ideal for use with community databases, wikis, and analysis tools.

This tool enables you to quickly build structured datasets for:
- Weapons  
- Attachments  
- Quick Use Items  
- Materials  
- Benches  
- Keys  

---

## ✨ Features

| Feature | Description |
|----------|--------------|
| 🎨 **Modern Dark UI** | Clean, flat interface using [TTKBootstrap](https://pypi.org/project/ttkbootstrap/) |
| 📁 **Six Data Categories** | Weapons, Attachments, Quick Use, Materials, Benches, and Keys |
| ➕ **Manual + Batch Entry** | Add single items or import multiple at once by selecting image files |
| 🧠 **Auto Name Generation** | Automatically converts image filenames into item names |
| ⚖️ **Compare & Replace** | Highlights differences when duplicates are detected before replacing |
| ✏️ **Inline Editing** | Double-click cells to edit entries directly in the table |
| 🔍 **Live Search** | Instantly filter entries by name |
| 💾 **JSON Integration** | Outputs structured JSON ready for databases or APIs |
| ⚙️ **Persistent Settings** | Remembers file paths and image folders in `config.json` |

---

## 🧩 Example JSON Output

```json
[
  {
    "name": "Anvil I",
    "image": "./images/weapons/anvil-i.webp",
    "link": "https://metaforge.app/arc-raiders/items/anvil-i"
  },
  {
    "name": "Rivet Gun",
    "image": "./images/weapons/rivet-gun.webp",
    "link": "https://metaforge.app/arc-raiders/items/rivet-gun"
  }
]
```

Each category exports to its own JSON file, making it easy to merge data into web databases, wikis, or backend APIs.

🧠 Designed for the Arc Raiders Community

This project supports collaborative data collection for Arc Raiders, helping players and community members:

Document weapon stats, attachments, and unlocks

Map out crafting recipes and materials

Track bench functions and trader inventories

Build datasets for analytical dashboards and web tools

It also aligns with the MetaForge Arc Raiders API for future automatic linking and synchronization.

🧰 Tech Stack
Component	Technology
Language	Python 3.10+
Framework	Tkinter + TTKBootstrap

Storage	JSON
Platform	Windows, macOS, Linux

## Installation 
git clone https://github.com/manlikedex/arc-raiders-data-entry-suite.git
cd arc-raiders-data-entry-suite

pip install ttkbootstrap

python game_data_suite.py

Launch the app

Open Settings in any tab to select or create a JSON file to update

Add entries manually — or use “Add Multiple (Select Images)” to import many at once

Review duplicates with Compare & Replace

Click Save to update your JSON file

Each category’s path and image directory are saved in config.json for next time.

🔮 Roadmap

 MetaForge API integration for automatic item link fetching

 CSV / Excel export options

 Image preview thumbnails

 Collaborative data sync

 Cloud upload for shared databases

🤝 Contributing

Contributions are welcome!
If you’d like to improve the app, add Arc Raiders-specific fields, or expand API support:

Fork the repo

Commit your changes

Submit a pull request

🪪 License

This project is released under the MIT License
 — free for both personal and commercial use.

❤️ Acknowledgments

The Arc Raiders community for inspiring open data collaboration

The MetaForge API team for making structured data accessible

The TTKBootstrap developers for their beautiful modern Tkinter theme

📢 Feedback

Have ideas for improvements or integrations?
Open an issue or start a discussion on GitHub — contributions, bug reports, and feature suggestions are all welcome!

Together, we can build the ultimate Arc Raiders data toolkit for the community. ⚙️
