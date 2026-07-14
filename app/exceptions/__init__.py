class ImportErrorBase(Exception):
    status_code = 400
    def __init__(self, detail: str): self.detail = detail
class UnsupportedFileError(ImportErrorBase):
    status_code = 415


class FileTooLargeError(ImportErrorBase):
    status_code = 413


class MissingColumnsError(ImportErrorBase):
    status_code = 422


class EmptyFileError(ImportErrorBase):
    status_code = 422


class CorruptedFileError(ImportErrorBase):
    status_code = 422


class DatabaseOperationError(ImportErrorBase):
    status_code = 500
