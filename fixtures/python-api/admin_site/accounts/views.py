from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, JsonResponse
from django.utils.safestring import mark_safe
from django.views.decorators.csrf import csrf_exempt


@csrf_exempt
@login_required
def update_profile(request):
    request.user.first_name = request.POST.get("first_name", "")
    request.user.email = request.POST.get("email", request.user.email)
    request.user.save()
    return JsonResponse({"ok": True})


@login_required
def profile_card(request):
    bio = request.user.profile.bio
    return HttpResponse(mark_safe(f"<div class='bio'>{bio}</div>"))
