from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import IntegrityError
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from pokedex.models import Pokemon

from .models import TEAM_SIZE, Team, TeamMember


class OwnTeamsMixin(LoginRequiredMixin):
    """Every team query is limited to the logged-in user's own teams."""

    def get_queryset(self):
        return Team.objects.filter(user=self.request.user)


class TeamListView(OwnTeamsMixin, ListView):
    context_object_name = 'teams'


class TeamDetailView(OwnTeamsMixin, DetailView):
    context_object_name = 'team'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        members = {m.slot: m for m in self.object.members.select_related('pokemon')}
        ctx['slots'] = [(n, members.get(n)) for n in range(1, TEAM_SIZE + 1)]
        return ctx


class TeamCreateView(LoginRequiredMixin, CreateView):
    model = Team
    fields = ['name']

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)


class TeamUpdateView(OwnTeamsMixin, UpdateView):
    fields = ['name']


class TeamDeleteView(OwnTeamsMixin, DeleteView):
    success_url = reverse_lazy('team_list')


@login_required
@require_POST
def add_member(request):
    try:
        team_id = int(request.POST.get('team', ''))
        number = int(request.POST.get('pokemon', ''))
    except ValueError:
        return HttpResponseBadRequest('Time ou Pokémon inválidos.')

    team = get_object_or_404(Team, pk=team_id, user=request.user)
    pokemon = get_object_or_404(Pokemon, number=number)

    '''if team.members.filter(pokemon=pokemon).exists():
        messages.error(request, '%s já está em %s.' % (pokemon.display_name, team.name))
        return redirect(team)'''

    slot = team.next_free_slot()
    if slot is None:
        messages.error(request, '%s não possue slots vazios (%d de %d).' % (team.name, TEAM_SIZE, TEAM_SIZE))
        return redirect(team)

    try:
        TeamMember.objects.create(team=team, pokemon=pokemon, slot=slot)
    except IntegrityError:
        messages.error(request, 'Esse slot já foi utilizado. Por favor tente novamente.')
    else:
        messages.success(request, '%s foi adicionado a %s.' % (pokemon.display_name, team.name))
    return redirect(team)


@login_required
@require_POST
def remove_member(request, pk, slot):
    team = get_object_or_404(Team, pk=pk, user=request.user)
    TeamMember.objects.filter(team=team, slot=slot).delete()
    return redirect(team)
