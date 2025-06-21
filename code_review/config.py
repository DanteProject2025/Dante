import pathlib
import logging

# Configuration object with expected attributes
class Config:
    def __init__(self):
        # Directory for caching data, e.g. Chroma DB files
        self.cache_dir = pathlib.Path(__file__).parent / "cache"
        self.cache_enabled = True

        # File reading buffer size for flake8 or similar
        self.file_read_buffer = 8192

        # Max source file size to analyze (bytes)
        self.max_file_size = 100_000

        # Threshold for "long functions" in lines
        self.long_function_threshold = 50

        # Maximum parallel workers for analysis
        self.max_workers = 4

        # Embedding model name to use
        self.embedding_model_name = "all-MiniLM-L6-v2"


cfg = Config()

# Setup basic logger for the package
logger = logging.getLogger("code_review")
logging.basicConfig(
    level=logging.DEBUG,
    format="[%(levelname)s] %(asctime)s - %(name)s - %(message)s",
)
