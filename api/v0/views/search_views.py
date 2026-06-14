# api/v1/views/search_views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from api.v0.services.search_service import SearchService

search_service = SearchService()


class GlobalSearchView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    def get(self, request):
        query = request.GET.get('q', '').strip()
        
        if len(query) < 2:
            return Response({
                "status": "error",
                "message": "Query must be at least 2 characters long"
            })

        results = search_service.search(request.user, query)
        
        return Response({
            "status": "success",
            "data": {
                "query": query,
                "count": len(results),
                "results": results[:30]
            }
        })