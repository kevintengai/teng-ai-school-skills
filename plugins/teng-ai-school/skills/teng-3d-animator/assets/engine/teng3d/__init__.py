"""The 3D kit. A film is one file that starts with: from teng3d import *"""
from .basics import *
from .film import Film, Thing, view
from .robot import Robot
from .props import *
from . import faces, looks, props

__all__ = [n for n in dir() if not n.startswith('_')]
