from django.http import HttpResponse

def test_view(request):
    return HttpResponse("Test Phase 1")
