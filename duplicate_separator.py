import os
import re
from qgis.PyQt.QtCore import QSettings, QTranslator, QCoreApplication
from qgis.PyQt.QtGui import QIcon
from qgis.PyQt.QtWidgets import QAction, QFileDialog
from qgis.core import (
    QgsProject,
    QgsVectorLayer,
    QgsVectorFileWriter,
    QgsGeometry,
    QgsWkbTypes,
    Qgis,
)


class DuplicateSeparator:
    def __init__(self, iface):
        self.iface = iface
        self.plugin_dir = os.path.dirname(__file__)
        self.actions = []
        self.menu = self.tr(u"&Duplicate Geometry Separator")
        self.toolbar = self.iface.addToolBar(u"Duplicate Geometry Separator")
        self.toolbar.setObjectName(u"DuplicateGeometrySeparator")

        locale = QSettings().value("locale/userLocale")
        if locale:
            locale_code = str(locale)[0:2]
            locale_path = os.path.join(
                self.plugin_dir,
                "i18n",
                f"DuplicateSeparator_{locale_code}.qm",
            )
            if os.path.exists(locale_path):
                self.translator = QTranslator()
                self.translator.load(locale_path)
                QCoreApplication.installTranslator(self.translator)

    def tr(self, message):
        return QCoreApplication.translate("DuplicateSeparator", message)

    def add_action(
        self,
        icon_path,
        text,
        callback,
        enabled_flag=True,
        add_to_menu=True,
        add_to_toolbar=True,
        status_tip=None,
        whats_this=None,
        parent=None,
    ):
        icon = QIcon(icon_path)
        action = QAction(icon, text, parent)
        action.triggered.connect(callback)
        action.setEnabled(enabled_flag)

        if status_tip is not None:
            action.setStatusTip(status_tip)
        if whats_this is not None:
            action.setWhatsThis(whats_this)
        if add_to_toolbar:
            self.toolbar.addAction(action)
        if add_to_menu:
            self.iface.addPluginToMenu(self.menu, action)

        self.actions.append(action)
        return action

    def initGui(self):
        icon_path = os.path.join(self.plugin_dir, "icon.png")
        self.add_action(
            icon_path,
            text=self.tr(u"Separate Clean & Duplicate Geometries"),
            callback=self.run,
            parent=self.iface.mainWindow(),
        )

    def unload(self):
        for action in self.actions:
            self.iface.removePluginMenu(
                self.tr(u"&Duplicate Geometry Separator"),
                action,
            )
            self.iface.removeToolBarIcon(action)
        self.actions.clear()
        if self.toolbar is not None:
            self.toolbar.setParent(None)
            self.toolbar.deleteLater()
            self.toolbar = None

    @staticmethod
    def _sanitize_filename(name):
        cleaned = re.sub(r'[\\/*?:"<>|]+', "_", name).strip()
        return cleaned if cleaned else "output_layer"

    def _write_vector_layer(
        self,
        features,
        fields,
        wkb_type,
        crs,
        output_path,
        layer_name,
        driver_name="ESRI Shapefile",
    ):
        mem_layer = QgsVectorLayer(
            f"{QgsWkbTypes.displayString(wkb_type)}?crs={crs.authid()}",
            layer_name,
            "memory",
        )
        provider = mem_layer.dataProvider()
        provider.addAttributes(fields)
        mem_layer.updateFields()
        if features:
            provider.addFeatures(features)
        mem_layer.updateExtents()

        options = QgsVectorFileWriter.SaveVectorOptions()
        options.driverName = driver_name
        options.fileEncoding = "UTF-8"
        if os.path.exists(output_path):
            options.actionOnExistingFile = (
                QgsVectorFileWriter.ActionOnExistingFile.CreateOrOverwriteFile
            )

        transform_context = QgsProject.instance().transformContext()
        error_code, error_message, _, _ = QgsVectorFileWriter.writeAsVectorFormatV3(
            mem_layer,
            output_path,
            transform_context,
            options,
        )
        return error_code, error_message

    def run(self):
        layer = self.iface.activeLayer()

        if not layer or not isinstance(layer, QgsVectorLayer):
            self.iface.messageBar().pushMessage(
                "Error",
                "Please select a valid vector layer in the Layers panel first.",
                level=Qgis.MessageLevel.Critical,
                duration=4,
            )
            return

        last_dir = QSettings().value(
            "DuplicateSeparator/lastOutputDir", os.path.expanduser("~")
        )
        output_dir = QFileDialog.getExistingDirectory(
            self.iface.mainWindow(),
            "Select Output Folder",
            last_dir,
            QFileDialog.Option.ShowDirsOnly
            | QFileDialog.Option.DontResolveSymlinks,
        )

        if not output_dir:
            self.iface.messageBar().pushMessage(
                "Cancelled",
                "No output folder was selected.",
                level=Qgis.MessageLevel.Info,
                duration=3,
            )
            return

        QSettings().setValue("DuplicateSeparator/lastOutputDir", output_dir)

        seen_geometries = set()
        clean_features = []
        duplicate_features = []

        for feat in layer.getFeatures():
            geom = feat.geometry()
            if geom.isNull() or geom.isEmpty():
                clean_features.append(feat)
                continue

            geom_copy = QgsGeometry(geom)
            geom_copy.normalize()
            wkt = geom_copy.asWkt()

            if wkt in seen_geometries:
                duplicate_features.append(feat)
            else:
                seen_geometries.add(wkt)
                clean_features.append(feat)

        source_lower = layer.source().lower()
        if ".gpkg" in source_lower:
            driver_name = "GPKG"
            ext = ".gpkg"
        else:
            driver_name = "ESRI Shapefile"
            ext = ".shp"

        base_name = self._sanitize_filename(layer.name())
        clean_name = f"{base_name}_Clean"
        dup_name = f"{base_name}_Removed_Duplicates"

        clean_path = os.path.join(output_dir, f"{clean_name}{ext}")
        dup_path = os.path.join(output_dir, f"{dup_name}{ext}")

        err_clean, msg_clean = self._write_vector_layer(
            clean_features,
            layer.fields(),
            layer.wkbType(),
            layer.crs(),
            clean_path,
            clean_name,
            driver_name,
        )
        err_dup, msg_dup = self._write_vector_layer(
            duplicate_features,
            layer.fields(),
            layer.wkbType(),
            layer.crs(),
            dup_path,
            dup_name,
            driver_name,
        )

        if (
            err_clean != QgsVectorFileWriter.WriterError.NoError
            or err_dup != QgsVectorFileWriter.WriterError.NoError
        ):
            self.iface.messageBar().pushMessage(
                "Export Error",
                f"Clean: {msg_clean or 'OK'} | Duplicates: {msg_dup or 'OK'}",
                level=Qgis.MessageLevel.Critical,
                duration=6,
            )
            return

        loaded_clean = QgsVectorLayer(clean_path, clean_name, "ogr")
        loaded_dup = QgsVectorLayer(dup_path, dup_name, "ogr")

        if loaded_clean.isValid():
            QgsProject.instance().addMapLayer(loaded_clean)
        if loaded_dup.isValid():
            QgsProject.instance().addMapLayer(loaded_dup)

        self.iface.messageBar().pushMessage(
            "Success",
            f"Saved to folder! Clean: {len(clean_features)} | Removed Duplicates: {len(duplicate_features)}",
            level=Qgis.MessageLevel.Success,
            duration=5,
        )
