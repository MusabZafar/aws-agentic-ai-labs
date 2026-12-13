"""Consistent failures at the CLI boundary. Avoid dumping model inputs and SDK responses."""

import sqlite3
import subprocess
import sys
from collections.abc import Callable

from botocore.exceptions import BotoCoreError, ClientError, NoCredentialsError
from pydantic import ValidationError
from pypdf.errors import PdfReadError


def run(main: Callable[[], None]) -> None:
    try:
        main()
        return
    except KeyboardInterrupt:
        raise SystemExit(130) from None
    except NoCredentialsError:
        reason = "AWS credentials missing. Check the selected profile or execution role."
    except ClientError as exc:
        code = exc.response.get("Error", {}).get("Code", "Unknown")
        reason = f"AWS {exc.operation_name} failed ({code}). Check credentials, permissions, region and model."
    except BotoCoreError as exc:
        reason = f"AWS client failure ({type(exc).__name__}). Check configuration and connectivity."
    except ValidationError as exc:
        reason = f"Schema validation failed with {exc.error_count()} error(s)."
    except ExceptionGroup:
        reason = "A concurrent task failed. Check the MCP server, model access and connectivity."
    except subprocess.CalledProcessError:
        reason = "The packaging command failed. Check the dependency installer output."
    except PdfReadError:
        reason = "Unable to read the PDF. Use a valid unencrypted document."
    except TimeoutError:
        reason = "Operation timed out."
    except (OSError, sqlite3.Error) as exc:
        reason = f"Storage or I/O failure ({type(exc).__name__}). Check the path and permissions."
    except ValueError as exc:
        reason = str(exc)
    print(f"Error: {reason}", file=sys.stderr)
    raise SystemExit(1)
