from config import MAX_CONTEXT_CHARS


class ContextBuilder:

    @staticmethod
    def build(
        documents,
        max_chars=MAX_CONTEXT_CHARS
    ):

        if not documents:

            return ""

        sections = []
        total_chars = 0

        for index, document in enumerate(
            documents,
            start=1
        ):

            content = (
                document.page_content
                .strip()
            )

            if not content:
                continue

            metadata = (
                document.metadata
                or {}
            )

            source = (
                metadata.get("source_file")
                or metadata.get("source")
                or "Unknown document"
            )

            section = (
                f"--- DOCUMENT {index} ---\n"
                f"Source: {source}\n\n"
                f"{content}\n"
            )

            if (
                total_chars +
                len(section)
                > max_chars
            ):

                break

            sections.append(section)

            total_chars += len(section)

        return "\n".join(sections)