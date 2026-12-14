import os
import email
import pandas as pd
import zipfile
from app.shared import log, config
from email import policy
from app.shared.utils import is_junk_email


class EmailPreparatorFactory:
    """
    A factory class for extract emails and prepare a dataset from a ZIP file.
    """

    # email_mapping_path = None
    email_df = pd.DataFrame()
    mapping_df = pd.DataFrame()

    def __init__(self):
        self.email_df = pd.DataFrame()
        self.mapping_df = pd.DataFrame()
        # self.email_mapping_path = os.path.join(config.DATA_DIR, config.MAPPING_LIST_FILE)
        self.email_zip_path = os.path.join(config.DATA_DIR, config.ZIPPED_FILE)

        log.info("EmailPreparatorFactory - Initialized")

    @staticmethod
    def extract_email_body(msg):
        """Extracts the plain text body from an email message."""
        if msg.is_multipart():
            for part in msg.walk():
                if part.get_content_type() == "text/plain":  # Extract plain text body
                    return part.get_payload(decode=True).decode(
                        "utf-8", errors="ignore"
                    )
        else:
            return msg.get_payload(decode=True).decode("utf-8", errors="ignore")

    def process_emails(self):
        """Processes emails directly from extracted files and returns a DataFrame."""

        status = self.extract_zipped_files()
        
        if not status:
            raise Exception("Failed to extract ZIP files!")

        email_results = []
        try:
            for root, _, files in os.walk("data"):
                log.debug(f"Scanning: {root} | Found Files: {files}")

                for file_name in files:
                    if file_name.endswith(".eml"):
                        # Get the folder name as the "category"
                        folder_name_as_category = os.path.basename(root) or "Root"

                        # Construct the full path of the .eml file
                        eml_path = os.path.join(root, file_name)
                        log.debug(
                            f"Found Category [ {folder_name_as_category} ] -> EML File: [ {file_name} ]")

                        # Read the email data
                        email_data = self.read_eml(eml_path, folder_name_as_category)
                        if email_data:
                            email_results.append(email_data)

        except Exception as e:
            log.error("Invalid ZIP file format!")
            return pd.DataFrame()

        self.email_df = pd.DataFrame(email_results, columns=config.DATASET_COLS)

        if not self.email_df.empty:
            log.info(f"Extracted Email Data and Prepared a Dataframe: {self.email_df.shape}")
            log.debug(self.email_df.head(50))
            # Dumping the extracted emails to a CSV file to validate the data
            self.email_df.to_csv(f"{os.path.join(config.DATA_DIR, config.EXTRACTED_CSV)}", index=False, encoding='utf-8')
        else:
            log.error("No emails were extracted!")
        return

    def extract_zipped_files(self, delete_after_extract: bool = False) -> bool:
        """
        Extracts all ZIP files from a specified directory (Except those inside __MACOSX folders).
        Optionally, delete the ZIP files after extraction.
        """
        success = False
        if not os.path.exists(self.email_zip_path):
            log.warn(f"Directory not found: {self.email_zip_path}")

        try:
            os.makedirs(config.DATA_DIR, exist_ok=True)
            # Extract the ZIP file
            with zipfile.ZipFile(self.email_zip_path, "r") as zip_ref:
                # Filter out files inside __MACOSX folder
                filtered_files = [
                    f for f in zip_ref.namelist() if not f.startswith("__MACOSX/")
                ]
                # Extract only the filtered files
                for filtered_file in filtered_files:
                    zip_ref.extract(filtered_file, config.DATA_DIR)

            log.debug(f"Extracted: {self.email_zip_path} → {config.DATA_DIR}")
            success = True

            # Optionally delete ZIP after extraction
            if delete_after_extract:
                os.remove(self.email_zip_path)
                log.info(f"Deleted ZIP file: {self.email_zip_path}")

        except zipfile.BadZipFile as e:
            log.error(f"Invalid ZIP file format: {self.email_zip_path} | Error: {e}")

        return success

    def read_eml(self, file_name, folder_name):
        """Reads an .eml file from the ZIP archive and extracts relevant email data."""
        try:
            with open(file_name, "rb") as eml_file:
                msg = email.message_from_bytes(eml_file.read(), policy=policy.default)

            email_subject = msg.get("Subject", "(No Subject)")
            email_body = self.extract_email_body(msg)
            from_email = msg.get("From", "").split("<")[-1].split(">")[0].strip()

            if is_junk_email(email_subject, email_body, from_email):
                log.debug(f"Junk email detected: {email_subject} | {from_email}")
                return None

            # Use the list of column name from config and the extracted data to create a dictionary
            result_dict = dict(
                zip(
                    config.DATASET_COLS,
                    [
                        folder_name,
                        os.path.basename(file_name),
                        email_subject,
                        email_body,
                    ],
                )
            )

            return result_dict

        except Exception as e:
            log.error(f"Error reading {file_name}: {e}")
            return None

    # def process_email_mapping(self):
    #     """Reads the email mapping from the Excel file and returns a DataFrame."""
    #     df = pd.read_excel(self.email_mapping_path)
    #     return df