from django.contrib import admin

from .models import Generation, Pokemon, Type

admin.site.register(Type)
admin.site.register(Generation)


@admin.register(Pokemon)
class PokemonAdmin(admin.ModelAdmin):
    list_display = ('number', 'name', 'generation')
    list_filter = ('generation', 'types')
    search_fields = ('name',)
