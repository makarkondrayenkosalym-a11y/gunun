package com.makar.gunun;

import com.makar.gunun.compat.tacz.TaczPackInstaller;
import com.makar.gunun.network.ModNetwork;
import com.makar.gunun.registry.ModItems;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;

@Mod(Gunun.MOD_ID)
public final class Gunun {
    public static final String MOD_ID = "gunun";
    public static final Logger LOGGER = LogManager.getLogger(MOD_ID);

    public Gunun() {
        IEventBus modBus = FMLJavaModLoadingContext.get().getModEventBus();

        // Keep the old internal item registration for worlds that already contain it.
        // The current playable Glock is supplied by the TaCZ gun pack.
        ModItems.ITEMS.register(modBus);
        ModNetwork.register();

        // Install our embedded ZIP before TaCZ performs its resource-pack scan.
        // Do not register the old vanilla creative tab: TaCZ provides the gun tab.
        TaczPackInstaller.install();
    }
}
