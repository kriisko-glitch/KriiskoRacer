using UnrealBuildTool;

public class KriiskoRacerTarget : TargetRules
{
	public KriiskoRacerTarget(TargetInfo Target) : base(Target)
	{
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		Type = TargetType.Game;
		ExtraModuleNames.Add("KriiskoRacer");
	}
}
