"""Procedural character rigs grouped by franchise. Imported & registered by engine/toon_cast.py."""
from .dr_doom import DOOM_PROPS, DoomSon, DoomWife, DrDoom, LatveriaChild, TonyVictor, YoungVictor
from .mr_bean import BEAN_PROPS, MrBean, Teddy
from .tom_jerry import TJ_PROPS, Jerry, OwnerLegs, Tom

EXTRA_CAST = {
    "tom": Tom,
    "jerry": Jerry,
    "owner_legs": OwnerLegs,
    "mr_bean": MrBean,
    "teddy": Teddy,
    "dr_doom": DrDoom,
    "tony_victor": TonyVictor,
    "doom_wife": DoomWife,
    "doom_son": DoomSon,
    "young_victor": YoungVictor,
    "latveria_child": LatveriaChild,
}

EXTRA_PROPS = {}
EXTRA_PROPS.update(TJ_PROPS)
EXTRA_PROPS.update(BEAN_PROPS)
EXTRA_PROPS.update(DOOM_PROPS)
