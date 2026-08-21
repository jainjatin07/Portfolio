class ContextBuilder:

    @staticmethod
    def build(
        documents,
        max_chars=10000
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

            page = metadata.get("page")

            if page is not None:

                source = (
                    f"{source}, "
                    f"page {page + 1}"
                )

            section = (
                f"--- SOURCE {index} ---\n"
                f"Document: {source}\n\n"
                f"{content}\n"
            )

            if (
                total_chars +
                len(section)
                > max_chars
            ):

                break

            sections.append(
                section
            )

            total_chars += len(
                section
            )

        return "\n".join(
            sections
        )