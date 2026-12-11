package com.makar.gunun;

import com.makar.gunun.network.ModNetwork;
import com.makar.gunun.registry.ModItems;
import com.makar.gunun.registry.ModCreativeTabs;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;

@Mod(Gunun.MOD_ID)
public final class Gunun {
    public static final String MOD_ID = "gunun";

    public Gunun() {
        IEventBus modBus = FMLJavaModLoadingContext.get().getModEventBus();
        ModItems.ITEMS.register(modBus);
        ModCreativeTabs.TABS.register(modBus);
        ModNetwork.register();
    }
}
