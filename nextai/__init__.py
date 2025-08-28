__version__ = '0.0.1'

try:
    from nextai.monkey_patches.override_meta import apply

    apply()
except:
    pass
