# -*- coding: utf-8 -*-

from . import controllers
from . import models
from . import wizards

# Optionally import hooks if needed

# Expose post_init_hook for Odoo
from .hooks import post_init_hook
