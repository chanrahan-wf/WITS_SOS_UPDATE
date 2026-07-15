import time
from dataclasses import dataclass

from googleapiclient.discovery import build

from src.config import Settings

DRIVE_QUERY = (
    "mimeType='application/vnd.google-apps.document' "
    "and name contains 'Mallow:SOS Brief' "
    "and trashed=false"
)


@dataclass(frozen=True)
class BriefDocument:
    file_id: str
    name: str
    week_number: int
    week_date: str
    web_view_link: str
    modified_time: str


class DriveClient:
    def __init__(self, credentials, settings: Settings) -> None:
        self._settings = settings
        self._drive = build("drive", "v3", credentials=credentials)
        self._docs = build("docs", "v1", credentials=credentials)

    def search_briefs(self) -> tuple[list[BriefDocument], list[str]]:
        raw_files: list[dict] = []
        page_token = None

        while True:
            response = (
                self._drive.files()
                .list(
                    q=DRIVE_QUERY,
                    corpora="allDrives",
                    includeItemsFromAllDrives=True,
                    supportsAllDrives=True,
                    fields="nextPageToken,files(id,name,modifiedTime,webViewLink)",
                    pageSize=100,
                    pageToken=page_token,
                )
                .execute()
            )
            raw_files.extend(response.get("files", []))
            page_token = response.get("nextPageToken")
            if not page_token:
                break

        matched: list[BriefDocument] = []
        filtered_out: list[str] = []

        for file in raw_files:
            name = file.get("name", "")
            match = self._settings.filename_pattern.match(name)
            if not match:
                filtered_out.append(name)
                continue

            matched.append(
                BriefDocument(
                    file_id=file["id"],
                    name=name,
                    week_number=int(match.group(1)),
                    week_date=match.group(2).strip(),
                    web_view_link=file.get(
                        "webViewLink",
                        f"https://docs.google.com/document/d/{file['id']}/edit",
                    ),
                    modified_time=file.get("modifiedTime", ""),
                )
            )

        matched.sort(key=lambda doc: doc.week_number)
        return matched, filtered_out

    def fetch_document(self, file_id: str) -> dict:
        return self._docs.documents().get(documentId=file_id).execute()

    def fetch_documents(
        self, briefs: list[BriefDocument], delay_seconds: float = 0.2
    ) -> list[tuple[BriefDocument, dict]]:
        results: list[tuple[BriefDocument, dict]] = []
        for i, brief in enumerate(briefs):
            if i > 0:
                time.sleep(delay_seconds)
            doc = self.fetch_document(brief.file_id)
            results.append((brief, doc))
        return results
