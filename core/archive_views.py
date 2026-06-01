from django.http import FileResponse
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema, OpenApiResponse

from .archive_exports import ARCHIVE_DATASETS, generate_archives, latest_archive


class ArchiveGenerateView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Archive'],
        summary='Generate archives',
        request=None,
        responses={201: OpenApiResponse(description='Archives generated successfully')}
    )
    def post(self, request):
        if request.user.role != 'ADMIN' and not request.user.is_staff:
            return Response({'error': 'Admin access required'}, status=status.HTTP_403_FORBIDDEN)
        generated = generate_archives()
        return Response({'generated': generated}, status=status.HTTP_201_CREATED)


class ArchiveDownloadView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=['Archive'],
        summary='Download archive',
        responses={200: OpenApiResponse(description='Archive file')}
    )
    def get(self, request, dataset, file_format):
        if request.user.role != 'ADMIN' and not request.user.is_staff:
            return Response({'error': 'Admin access required'}, status=status.HTTP_403_FORBIDDEN)

        if dataset not in ARCHIVE_DATASETS or file_format not in ('csv', 'pdf'):
            return Response({'error': 'Unsupported archive export'}, status=status.HTTP_404_NOT_FOUND)

        path = latest_archive(dataset, file_format)
        if not path:
            generated = generate_archives()
            path = latest_archive(dataset, file_format)
            if not path:
                return Response({'error': 'Archive export not found', 'generated': generated}, status=status.HTTP_404_NOT_FOUND)

        content_type = 'text/csv' if file_format == 'csv' else 'application/pdf'
        return FileResponse(path.open('rb'), as_attachment=True, filename=path.name, content_type=content_type)
