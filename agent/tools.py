import os
import logging
from langchain_core.tools import tool

logger = logging.getLogger(__name__)

@tool
def read_document(filepath: str) -> str:
    """Reads the content of a documentation file.
    
    Args:
        filepath: The path to the file to read.
    """
    logger.info(f"[Tool Call] read_document input: {filepath}")
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            logger.info(f"[Tool Result] read_document output length: {len(content)} chars")
            return content
    except Exception as e:
        error_msg = f"Error reading file: {e}"
        logger.error(f"[Tool Error] read_document: {error_msg}")
        return error_msg

@tool
def list_documents(directory: str) -> str:
    """Lists all markdown documentation files in a directory (recursive).
    
    Args:
        directory: The root directory to search.
    """
    logger.info(f"[Tool Call] list_documents input: {directory}")
    docs = []
    try:
        for root, _, files in os.walk(directory):
            for file in files:
                if file.endswith('.md'):
                    # Return relative paths for cleaner context
                    full_path = os.path.join(root, file)
                    docs.append(full_path)
        
        result = "\n".join(docs) if docs else "No markdown files found."
        logger.info(f"[Tool Result] list_documents found: {len(docs)} files")
        return result
    except Exception as e:
        error_msg = f"Error listing files: {e}"
        logger.error(f"[Tool Error] list_documents: {error_msg}")
        return error_msg
