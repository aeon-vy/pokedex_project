from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse

TEAM_SIZE = 6


class Team(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='teams',
    )
    name = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return '%s (%s)' % (self.name, self.user)

    def get_absolute_url(self):
        return reverse('team_detail', args=[self.pk])

    def next_free_slot(self):
        """Lowest unused slot from 1 to TEAM_SIZE, or None if the team is full."""
        used = set(self.members.values_list('slot', flat=True))
        return next((s for s in range(1, TEAM_SIZE + 1) if s not in used), None)


class TeamMember(models.Model):
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='members')
    pokemon = models.ForeignKey(
        'pokedex.Pokemon', on_delete=models.PROTECT, related_name='+'
    )
    slot = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(TEAM_SIZE)]
    )

    class Meta:
        ordering = ['slot']
        constraints = [
            models.UniqueConstraint(fields=['team', 'slot'], name='unique_slot_per_team')#, models.UniqueConstraint(fields=['team', 'pokemon'], name='unique_pokemon_per_team'),
        ]

    def __str__(self):
        return '%s slot %d: %s' % (self.team.name, self.slot, self.pokemon)
