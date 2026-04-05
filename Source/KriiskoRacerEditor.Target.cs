using UnrealBuildTool;

public class KriiskoRacerEditorTarget : TargetRules
{
	public KriiskoRacerEditorTarget(TargetInfo Target) : base(Target)
	{
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		Type = TargetType.Editor;
		ExtraModuleNames.Add("KriiskoRacer");
	}
}
