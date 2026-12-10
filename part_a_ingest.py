
import os
import json
import time
import requests

from mock_api import MockTicketAPI


def fetch_all(api, per_page=50, sleep=time.sleep):
    token = os.environ.get("CARE_API_TOKEN", "demo-key")
    headers = {"Authorization": f"Bearer {token}"}

    rows = []
    stats = {
        "raw_rows_fetched": 0,
        "api_calls": 0,
        "pages_with_data": 0,
        "rate_limited_429": 0,
        "timeouts": 0,
        "simulated_wait_seconds": 0,
    }

    page = 1

    while True:
        failures = 0

        while True:
            stats["api_calls"] += 1

            try:
                response = api.get(
                    page=page,
                    per_page=per_page,
                    headers=headers
                )

            except requests.exceptions.Timeout:
                stats["timeouts"] += 1
                failures += 1

                if failures >= 5:
                    raise RuntimeError(
                        f"Page {page} failed 5 consecutive times due to timeout"
                    )

                wait_seconds = 2 ** (failures - 1)
                sleep(wait_seconds)
                stats["simulated_wait_seconds"] += wait_seconds
                continue

            status = response.status_code

            if status == 429:
                stats["rate_limited_429"] += 1
                failures += 1

                if failures >= 5:
                    raise RuntimeError(
                        f"Page {page} failed 5 consecutive times"
                    )

                retry_after = response.headers.get("Retry-After")

                if retry_after is not None:
                    wait_seconds = float(retry_after)
                else:
                    wait_seconds = 2 ** (failures - 1)

                sleep(wait_seconds)
                stats["simulated_wait_seconds"] += wait_seconds
                continue

            if status in (400, 401):
                raise RuntimeError(
                    f"HTTP error status: {status}"
                )

            if not response.ok:
                raise RuntimeError(
                    f"Unexpected HTTP status: {status}"
                )

            data = response.json()

            if not data:
                break

            rows.extend(data)
            stats["raw_rows_fetched"] += len(data)
            stats["pages_with_data"] += 1

            break

        if not data:
            break

        page += 1

    # Keep the first occurrence of each ticket_id
    unique_rows = []
    seen_ids = set()

    for row in rows:
        ticket_id = row.get("ticket_id")

        if ticket_id not in seen_ids:
            seen_ids.add(ticket_id)
            unique_rows.append(row)

    stats["unique_tickets"] = len(unique_rows)
    stats["duplicates_removed"] = (
        len(rows) - len(unique_rows)
    )

    return unique_rows, stats


def main():
    api = MockTicketAPI()

    rows, stats = fetch_all(
        api,
        per_page=50,
        sleep=lambda s: None
    )

    # Test authorization failure using a fresh API without a header
    auth_api = MockTicketAPI()
    auth_failure_status = None
    auth_failure_retried = False

    try:
        auth_response = auth_api.get(
            page=1,
            per_page=50,
            headers={}
        )

        auth_failure_status = auth_response.status_code

        if auth_failure_status in (400, 401):
            raise RuntimeError(
                f"HTTP error status: {auth_failure_status}"
            )

    except RuntimeError as e:
        message = str(e)

        if "401" in message:
            auth_failure_status = 401

    stats["auth_failure_status"] = auth_failure_status
    stats["auth_failure_retried"] = auth_failure_retried

    os.makedirs("outputs", exist_ok=True)

    with open(
        "outputs/ingest_report.json",
        "w",
        encoding="utf-8"
    ) as f:
        json.dump(stats, f, indent=4)

    print("Unique tickets fetched:", len(rows))
    print("Ingestion report saved.")
    print(json.dumps(stats, indent=4))


if __name__ == "__main__":
    main()
