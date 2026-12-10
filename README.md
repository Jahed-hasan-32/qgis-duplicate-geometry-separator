# Duplicate Geometry Separator (QGIS Plugin)

A lightweight, one-click QGIS plugin that separates **clean unique geometries** and **removed duplicate geometries** into two separate vector layers with an interactive output folder picker.

**Repository:** [https://github.com/Jahed-hasan-32/qgis-duplicate-geometry-separator](https://github.com/Jahed-hasan-32/qgis-duplicate-geometry-separator)

## Features
- **One-Click Execution:** Run directly from the QGIS toolbar with a single click.
- **Output Folder Picker:** Prompts for a target folder and remembers the last used directory.
- **Vertex-Order Safe Detection:** Normalizes geometries before comparison so identical polygons/lines with different vertex start points or winding directions are accurately detected as duplicates.
- **Automatic Export & Loading:** Saves `<layer_name>_Clean` and `<layer_name>_Removed_Duplicates` (matching `.gpkg` or `.shp` format) and loads both layers into the active QGIS project.
- **Preserves CRS & Attributes:** Retains the original Coordinate Reference System (CRS) and all attribute fields.

## Installation

### Method 1: Install from ZIP (Recommended)
1. Download `duplicate_separator.zip` from `release/duplicate_separator.zip` or the [Releases](https://github.com/Jahed-hasan-32/qgis-duplicate-geometry-separator/releases) section.
2. Open **QGIS** and go to **Plugins > Manage and Install Plugins... > Install from ZIP**.
3. Browse and select the downloaded ZIP file, then click **Install Plugin**.

### Method 2: Manual Installation
1. Copy the `duplicate_separator` folder into your QGIS active profile's plugin directory:
   - **Windows:** `C:\Users\<YourUsername>\AppData\Roaming\QGIS\QGIS3\profiles\default\python\plugins`
   - **Linux:** `~/.local/share/QGIS/QGIS3/profiles/default/python/plugins`
   - **macOS:** `~/Library/Application Support/QGIS/QGIS3/profiles/default/python/plugins`
2. Restart QGIS (or use **Plugin Reloader**) and enable **Duplicate Geometry Separator** under **Plugins > Manage and Install Plugins > Installed**.

## Usage
1. Select the target vector layer in the QGIS **Layers** panel.
2. Click the **Duplicate Geometry Separator** icon on the toolbar.
3. Choose the destination folder in the **Select Output Folder** dialog.
4. Two new files (`<layer_name>_Clean` and `<layer_name>_Removed_Duplicates`) will be saved to the selected folder and added to your project.

## Author
- **Name:** MD Jahed Hasan
- **Email:** jahed.acad@gmail.com
- **Minimum QGIS Version:** 3.0 (Tested on QGIS 3.40.11-Bratislava)

## License
This project is open-source and available under the [GNU General Public License v2.0 (GPL-2.0)](https://www.gnu.org/licenses/old-licenses/gpl-2.0.html).
