from django.shortcuts import render
from rest_framework.views import APIView
from django.http import JsonResponse
from rest_framework.response import Response
from rest_framework import status
# Create your views here.
from referencecloud.apps.company.models import Company
STATIC_RESOURCES = {
    'companyindustry': Company.Size,
    'companysize': Company.Industry
}


class ResourceAPIView(APIView):
    """Company Industry List view """

    def get(self, request, *args, **kwargs):

        resource = kwargs.get('resource')
        if resource not in STATIC_RESOURCES:
            return Response(data={'Invalid Resource'}, status=status.HTTP_404_NOT_FOUND)

        data = STATIC_RESOURCES[resource]
        data = [{'value': d.value, 'name': d.name} for d in data]
        print(data)
        return JsonResponse(data, safe=False)
