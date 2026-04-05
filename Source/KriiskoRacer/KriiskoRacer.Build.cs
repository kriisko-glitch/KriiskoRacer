using UnrealBuildTool;

public class KriiskoRacer : ModuleRules
{
    public KriiskoRacer(ReadOnlyTargetRules Target) : base(Target)
    {
        PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;

        PublicDependencyModuleNames.AddRange(new string[]
        {
            "Core",
            "CoreUObject",
            "Engine",
            "InputCore",
            "ChaosVehicles",
            "PhysicsCore",
        });

        PrivateDependencyModuleNames.AddRange(new string[] { });
    }
}
