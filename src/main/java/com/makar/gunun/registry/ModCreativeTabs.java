package com.makar.gunun.registry;

import com.makar.gunun.Gunun;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.RegistryObject;

public final class ModCreativeTabs {
    public static final DeferredRegister<CreativeModeTab> TABS =
            DeferredRegister.create(Registries.CREATIVE_MODE_TAB, Gunun.MOD_ID);

    public static final RegistryObject<CreativeModeTab> WEAPONS = TABS.register(
            "weapons",
            () -> CreativeModeTab.builder()
                    .title(Component.translatable("itemGroup.gunun.weapons"))
                    .withTabsBefore(CreativeModeTabs.COMBAT)
                    .icon(() -> new ItemStack(com.makar.gunun.registry.ModItems.GLOCK_17.get()))
                    .displayItems((parameters, output) -> {
                        output.accept(ModItems.GLOCK_17.get());
                        output.accept(ModItems.NINE_MM_ROUND.get());
                    })
                    .build()
    );

    private ModCreativeTabs() {
    }
}
