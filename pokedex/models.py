from django.db import models


class Type(models.Model):
    name = models.CharField(max_length=20, unique=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name.title()


class Generation(models.Model):
    number = models.PositiveSmallIntegerField(unique=True)
    name = models.CharField(max_length=30) 

    class Meta:
        ordering = ['number']

    def __str__(self):
        return 'Geração %d' % self.number


class Pokemon(models.Model):
    number = models.PositiveIntegerField(unique=True) 
    name = models.CharField(max_length=60)
    generation = models.ForeignKey(
        Generation, on_delete=models.PROTECT, related_name='pokemon'
    )
    types = models.ManyToManyField(Type, related_name='pokemon')
    sprite_url = models.URLField(blank=True)
    cry_url = models.URLField(blank=True)
    desc = models.TextField(blank=True, null=True)

    class Meta:
        ordering = ['number']
        verbose_name_plural = 'pokemon'

    @property
    def display_name(self):
        return self.name.replace('-', ' ').title()

    def __str__(self):
        return '#%04d %s' % (self.number, self.display_name)
