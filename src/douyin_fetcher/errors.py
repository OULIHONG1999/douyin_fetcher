class FetcherError(RuntimeError):
    """Base error for this standalone tool."""

    code = "FETCHER_ERROR"


class ParseError(FetcherError):
    code = "PARSE_FAILED"


class StreamUrlNotFoundError(FetcherError):
    code = "NO_STREAM_FOUND"


class DownloadError(FetcherError):
    code = "DOWNLOAD_FAILED"
