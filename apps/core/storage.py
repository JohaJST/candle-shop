from whitenoise.storage import CompressedManifestStaticFilesStorage


class StaticStorage(CompressedManifestStaticFilesStorage):
    """Добавляет хеш и к файлам, подключённым через import в JS-модулях."""

    support_js_module_import_aggregation = True
