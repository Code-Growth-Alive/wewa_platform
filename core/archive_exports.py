import csv
from pathlib import Path

from django.conf import settings
from django.utils import timezone


ARCHIVE_DATASETS = ('rides', 'payments', 'sos')


def archive_dir():
    path = Path(settings.MEDIA_ROOT) / 'archives'
    path.mkdir(parents=True, exist_ok=True)
    return path


def write_csv(path, headers, rows):
    with path.open('w', newline='', encoding='utf-8') as handle:
        writer = csv.writer(handle)
        writer.writerow(headers)
        writer.writerows(rows)


def write_simple_pdf(path, title, headers, rows):
    lines = [title, f"Generated: {timezone.now().isoformat()}", ""]
    lines.append(" | ".join(headers))
    for row in rows[:200]:
        lines.append(" | ".join(str(item) for item in row))

    text = "\\n".join(lines).replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    stream = f"BT /F1 9 Tf 40 800 Td 12 TL ({text}) Tj ET"
    objects = [
        "1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj",
        "2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj",
        "3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >> endobj",
        "4 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj",
        f"5 0 obj << /Length {len(stream.encode('utf-8'))} >> stream\n{stream}\nendstream endobj",
    ]
    content = "%PDF-1.4\n"
    offsets = [0]
    for obj in objects:
        offsets.append(len(content.encode('utf-8')))
        content += obj + "\n"
    xref_pos = len(content.encode('utf-8'))
    content += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n"
    for offset in offsets[1:]:
        content += f"{offset:010d} 00000 n \n"
    content += f"trailer << /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n"
    path.write_bytes(content.encode('utf-8'))


def dataset_rows(dataset):
    if dataset == 'rides':
        from rides.models import Ride
        headers = ['id', 'customer_id', 'driver_id', 'status', 'estimated_price', 'final_price', 'created_at']
        rows = Ride.objects.order_by('-created_at').values_list(
            'id', 'customer_id', 'driver_id', 'status', 'estimated_price', 'final_price', 'created_at'
        )
    elif dataset == 'payments':
        from payments.models import Payment
        headers = ['id', 'ride_id', 'delivery_id', 'amount', 'method', 'status', 'transaction_id', 'created_at']
        rows = Payment.objects.order_by('-created_at').values_list(
            'id', 'ride_id', 'delivery_id', 'amount', 'method', 'status', 'transaction_id', 'created_at'
        )
    elif dataset == 'sos':
        from notifications.models import SOS
        headers = ['id', 'user_id', 'status', 'description', 'triggered_at', 'resolved_at']
        rows = SOS.objects.order_by('-triggered_at').values_list(
            'id', 'user_id', 'status', 'description', 'triggered_at', 'resolved_at'
        )
    else:
        raise ValueError('Unsupported dataset')
    return headers, list(rows)


def generate_archives():
    timestamp = timezone.now().strftime('%Y%m%d%H%M%S')
    generated = []
    for dataset in ARCHIVE_DATASETS:
        headers, rows = dataset_rows(dataset)
        csv_path = archive_dir() / f'{dataset}-{timestamp}.csv'
        pdf_path = archive_dir() / f'{dataset}-{timestamp}.pdf'
        write_csv(csv_path, headers, rows)
        write_simple_pdf(pdf_path, f'WEWA {dataset.title()} Export', headers, rows)
        generated.extend([str(csv_path), str(pdf_path)])
    return generated


def latest_archive(dataset, file_format):
    if dataset not in ARCHIVE_DATASETS or file_format not in ('csv', 'pdf'):
        return None
    matches = sorted(archive_dir().glob(f'{dataset}-*.{file_format}'), reverse=True)
    return matches[0] if matches else None
