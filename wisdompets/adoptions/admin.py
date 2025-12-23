from django.contrib import admin
from .models import Pet, Report
from django.contrib.auth import get_user_model
User = get_user_model()

@admin.register(Pet)
class PetAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'species', 'breed', 'status', 'submitter_user')
    search_fields = ('name', 'breed', 'species')
    list_filter = ('species', 'status')

@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ('id', 'pet_name', 'report_type', 'status', 'reporter', 'created_at')
    list_filter = ('report_type', 'status', 'created_at')
    search_fields = ('pet_name', 'species', 'location', 'contact_info')
    readonly_fields = ('created_at',)
    def name(self, obj):
        return obj.pet_name
    name.short_description = 'Name'

# Debug code commented out to avoid database queries during app initialization
# print("total reports:", Report.objects.count())
# for r in Report.objects.order_by('-created_at')[:50]:
#     print(r.id, r.pet_name, r.report_type, r.status, r.location, getattr(r.reporter, 'username', None))

# orphans = Report.objects.filter(reporter__isnull=True)
# print("orphan reports:", orphans.count())
# for r in orphans[:20]:
#     print(r.id, r.pet_name, r.location, r.created_at)
