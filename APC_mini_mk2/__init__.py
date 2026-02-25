from __future__ import absolute_import, print_function, unicode_literals
from _Framework.Capabilities import (
    CONTROLLER_ID_KEY,
    PORTS_KEY,
    NOTES_CC,
    SCRIPT,
    REMOTE,
    controller_id,
    inport,
    outport,
)
from .APC_mini_mk2 import APC_mini_mk2


def create_instance(c_instance):
    return APC_mini_mk2(c_instance)


def get_capabilities():
    return {
        CONTROLLER_ID_KEY: controller_id(
            vendor_id=2536,
            product_ids=[79],
            model_name=u'APC mini mk2',
        ),
        PORTS_KEY: [
            inport(props=[NOTES_CC, SCRIPT, REMOTE]),
            outport(props=[SCRIPT, REMOTE]),
        ],
    }
