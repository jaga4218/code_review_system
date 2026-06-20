from pylint.lint import Run
from pylint.reporters.text import TextReporter
from io import StringIO
import re


def run_pylint(file_path):

    try:

        output_buffer = StringIO()

        reporter = TextReporter(output_buffer)

        Run(
            [file_path],
            reporter=reporter,
            exit=False
        )

        output = output_buffer.getvalue()

        score_match = re.search(
            r"rated at ([0-9.]+)/10",
            output
        )

        score = (
            score_match.group(1)
            if score_match
            else "0"
        )

        issues = []

        for line in output.splitlines():

            if (
                "C0114" in line or
                "C0115" in line or
                "C0116" in line or
                "C0103" in line or
                "W0612" in line
            ):
                issues.append(line)

        return {
            "quality_score": score,
            "issues": issues
        }

    except Exception as e:

        return {
            "quality_score": "0",
            "issues": [],
            "error": str(e)
        }