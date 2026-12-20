# Where each Blueprint lives after the folder tidy-up
FOLDERS = {
    '01_Character': ['BP_Player'],
    '02_Enemy': ['BP_Enemy', 'BP_DefeatBubble'],
    '03_NPC_Shop': ['BP_NPC'],
    '04_Items': ['BP_Coin', 'BP_Cannon', 'BP_Cannonball', 'BP_Exit'],
    '05_UI': ['BP_GameHUD'],
    '06_GameSystem': ['BP_SideGM', 'BP_GI'],
}
WHERE = {bp: f for f, bps in FOLDERS.items() for bp in bps}
def path(name):
    return f'/Game/Side/{WHERE[name]}/{name}' if name in WHERE else '/Game/Side/' + name
