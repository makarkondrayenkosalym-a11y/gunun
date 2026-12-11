package com.makar.gunun.client.renderer;

import com.makar.gunun.registry.ModItems;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import software.bernie.geckolib.renderer.GeoItemRenderer;
import com.makar.gunun.item.Glock17Item;
import com.mojang.blaze3d.vertex.PoseStack;

/**
 * Uses GeckoLib only for world/hand rendering. Inventory, creative-tab,
 * item-frame and dropped-item previews use a plain baked icon item instead.
 * This keeps the creative inventory out of the GeoItemRenderer path.
 */
public class Glock17Renderer extends GeoItemRenderer<Glock17Item> {
    public Glock17Renderer() {
        super(new Glock17Model());
    }

    @Override
    public void renderByItem(ItemStack stack,
                             ItemDisplayContext displayContext,
                             PoseStack poseStack,
                             MultiBufferSource bufferSource,
                             int packedLight,
                             int packedOverlay) {
        if (displayContext == ItemDisplayContext.GUI
                || displayContext == ItemDisplayContext.GROUND
                || displayContext == ItemDisplayContext.FIXED) {
            Minecraft minecraft = Minecraft.getInstance();
            ItemStack preview = new ItemStack(ModItems.GLOCK_17_DISPLAY.get());
            minecraft.getItemRenderer().renderStatic(
                    preview,
                    displayContext,
                    packedLight,
                    packedOverlay,
                    poseStack,
                    bufferSource,
                    minecraft.level,
                    0
            );
            return;
        }

        super.renderByItem(stack, displayContext, poseStack, bufferSource, packedLight, packedOverlay);
    }
}
