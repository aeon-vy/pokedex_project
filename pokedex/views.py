from django.views.generic import DetailView, ListView

from .models import Generation, Pokemon, Type

# Whitelist
SORTS = {
    'number': 'number',
    '-number': '-number',
    'name': 'name',
    '-name': '-name',
}


class PokemonListView(ListView):
    paginate_by = 24
    context_object_name = 'pokemon_list'
    template_name = 'pokedex/pokemon_list.html'

    def get_queryset(self):
        qs = Pokemon.objects.select_related('generation').prefetch_related('types')
        params = self.request.GET

        type_name = params.get('type')
        if type_name:
            qs = qs.filter(types__name=type_name)

        gen = params.get('generation')
        if gen and gen.isdigit():
            qs = qs.filter(generation__number=int(gen))

        search = params.get('q', '').strip()
        if search:
            qs = qs.filter(name__icontains=search)

        return qs.order_by(SORTS.get(params.get('sort'), 'number'))

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['types'] = Type.objects.all()
        ctx['generations'] = Generation.objects.all()
        user = self.request.user
        ctx['user_teams'] = list(user.teams.all()) if user.is_authenticated else []
        return ctx


class PokemonDetailView(DetailView):
    model = Pokemon
    slug_field = 'number'
    slug_url_kwarg = 'number'
    context_object_name = 'pokemon'
    template_name = 'pokedex/pokemon_detail.html'

    def get_queryset(self):
        return Pokemon.objects.select_related('generation').prefetch_related('types')

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        current = self.object.number
        ctx['prev_pokemon'] = Pokemon.objects.filter(number__lt=current).order_by('-number').first()
        ctx['next_pokemon'] = Pokemon.objects.filter(number__gt=current).order_by('number').first()
        user = self.request.user
        ctx['user_teams'] = list(user.teams.all()) if user.is_authenticated else []
        return ctx
