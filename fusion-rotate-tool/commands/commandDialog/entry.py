import adsk.core
import math
import os
from ...lib import fusionAddInUtils as futil
from ... import config

app = adsk.core.Application.get()
ui = app.userInterface

CMD_ID = f'{config.COMPANY_NAME}_{config.ADDIN_NAME}_cmdDialog'
CMD_NAME = 'Rotate View'
CMD_Description = 'Rotate the current view to a specified angle'

IS_PROMOTED = True

WORKSPACE_ID = 'FusionSolidEnvironment'
PANEL_ID = 'SolidScriptsAddinsPanel'
COMMAND_BESIDE_ID = 'ScriptsManagerCommand'

ICON_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'resources', '')

local_handlers = []


def start():
    cmd_def = ui.commandDefinitions.addButtonDefinition(CMD_ID, CMD_NAME, CMD_Description, ICON_FOLDER)
    futil.add_handler(cmd_def.commandCreated, command_created)
    workspace = ui.workspaces.itemById(WORKSPACE_ID)
    panel = workspace.toolbarPanels.itemById(PANEL_ID)
    control = panel.controls.addCommand(cmd_def, COMMAND_BESIDE_ID, False)
    control.isPromoted = IS_PROMOTED


def stop():
    workspace = ui.workspaces.itemById(WORKSPACE_ID)
    panel = workspace.toolbarPanels.itemById(PANEL_ID)
    command_control = panel.controls.itemById(CMD_ID)
    command_definition = ui.commandDefinitions.itemById(CMD_ID)
    if command_control:
        command_control.deleteMe()
    if command_definition:
        command_definition.deleteMe()


def command_created(args: adsk.core.CommandCreatedEventArgs):
    inputs = args.command.commandInputs

    inputs.addValueInput(
        'angle_input',
        'Rotation Angle',
        'deg',
        adsk.core.ValueInput.createByReal(math.radians(45))
    )

    futil.add_handler(args.command.execute, command_execute, local_handlers=local_handlers)
    futil.add_handler(args.command.destroy, command_destroy, local_handlers=local_handlers)


def command_execute(args: adsk.core.CommandEventArgs):
    inputs = args.command.commandInputs
    angle_rad = inputs.itemById('angle_input').value

    viewport = app.activeViewport
    cam = viewport.camera

    eye = cam.eye
    target = cam.target

    forward = adsk.core.Vector3D.create(
        target.x - eye.x,
        target.y - eye.y,
        target.z - eye.z
    )
    forward.normalize()

    c = math.cos(angle_rad)
    s = math.sin(angle_rad)
    t = 1 - c
    x, y, z = forward.x, forward.y, forward.z

    current_up = cam.upVector
    ux, uy, uz = current_up.x, current_up.y, current_up.z

    new_up = adsk.core.Vector3D.create(
        (t*x*x + c)   * ux + (t*x*y - s*z) * uy + (t*x*z + s*y) * uz,
        (t*x*y + s*z) * ux + (t*y*y + c)   * uy + (t*y*z - s*x) * uz,
        (t*x*z - s*y) * ux + (t*y*z + s*x) * uy + (t*z*z + c)   * uz
    )

    cam.upVector = new_up
    cam.isSmoothTransition = True
    viewport.camera = cam


def command_destroy(args: adsk.core.CommandEventArgs):
    global local_handlers
    local_handlers = []
