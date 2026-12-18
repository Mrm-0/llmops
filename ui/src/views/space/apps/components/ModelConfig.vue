<script lang="ts" setup>
import { computed, onMounted, ref, watch } from 'vue'
import { cloneDeep } from 'lodash'
import { apiPrefix } from '@/config'
import { useGetLanguageModels } from '@/hooks/use-language-model'
import { useUpdateDraftAppConfig } from '@/hooks/use-app'

// 1.定义自定义组件所需数据
const props = defineProps({
  app_id: { type: String, default: '', required: true },
  model_config: {
    type: Object,
    default: () => {
      return {}
    },
    required: true
  },
  dialog_round: { type: Number, default: 3, required: true }
})
const emits = defineEmits(['update:model_config'])
const form = ref<any>({})
const {
  loading: languageModelsLoading,
  language_models,
  loadLanguageModels
} = useGetLanguageModels()
const { handleUpdateDraftAppConfig } = useUpdateDraftAppConfig()
const modelOptions = computed(() => {
  return language_models.value.map((language_model) => {
    return {
      isGroup: true,
      label: language_model.label,
      options: language_model.models.map((model) => {
        return {
          label: model.label,
          value: `${language_model.name}/${model.model_name}`
        }
      })
    }
  })
})

// 2.根据提供商+模型名从模型列表中查找模型实体
//   模型列表接口已携带完整的parameters参数定义，无需再单独请求模型详情接口，
//   避免历史遗留的无效模型（如已下线的deepseek-chat/gpt-4o-mini）触发not_found导致前端跳转404页面
const findModelEntity = (provider_name?: string, model_name?: string) => {
  const provider = language_models.value.find((item) => item.name === provider_name)
  return provider?.models?.find((item) => item.model_name === model_name)
}

// 3.根据模型实体构建默认参数值
const buildParameters = (model: any) => {
  return (model?.parameters || []).reduce(
    (acc: Record<string, any>, parameter: Record<string, any>) => {
      acc[parameter.name] = parameter.default ?? null
      return acc
    },
    {} as Record<string, any>
  )
}

// 4.计算当前选中的模型实体
const currentModel = computed(() => findModelEntity(form.value.provider, form.value.model))

// 5.校验当前模型是否有效，无效时回退到列表中第一个可用模型并回写
const syncModelWithOptions = () => {
  if (!language_models.value.length) return

  const matched = findModelEntity(form.value.provider, form.value.model)
  if (matched) {
    if (!form.value.parameters || Object.keys(form.value.parameters).length === 0) {
      form.value.parameters = buildParameters(matched)
    }
    return
  }

  const firstProvider = language_models.value.find((item) => item.models?.length > 0)
  const firstModel = firstProvider?.models?.[0]
  if (!firstProvider || !firstModel) return

  form.value.provider = firstProvider.name
  form.value.model = firstModel.model_name
  form.value.selectValue = `${firstProvider.name}/${firstModel.model_name}`
  form.value.parameters = buildParameters(firstModel)
  emits('update:model_config', {
    provider: firstProvider.name,
    model: firstModel.model_name,
    parameters: cloneDeep(form.value.parameters)
  })
}

// 6.定义选择模型处理器
const changeModel = (value: any): any => {
  // 6.1 使用/拆分出提供商+模型名字
  const [provider_name, model_name] = String(value || '').split('/')

  // 6.2 更新表单中的提供商+模型名
  form.value.provider = provider_name
  form.value.model = model_name

  // 6.3 根据新模型重新赋值parameters
  const model = findModelEntity(provider_name, model_name)
  if (model) {
    form.value.parameters = buildParameters(model)
  }
}

// 7.触发器隐藏处理器，提交数据进行更新
const hideModelTrigger = () => {
  // 7.1 校验模型信息是否存在
  if (!form.value.provider || !form.value.model) return

  // 7.2 提取表单模型配置
  const model_config = {
    provider: form.value.provider,
    model: form.value.model,
    parameters: cloneDeep(form.value.parameters || {})
  }

  // 7.3 提交应用草稿配置更新
  handleUpdateDraftAppConfig(props.app_id, {
    model_config: model_config,
    dialog_round: form.value.dialog_round
  }).then(() => emits('update:model_config', model_config))
}

watch(
  () => props.model_config,
  (newValue) => {
    // 1.完成表单数据初始化
    form.value['selectValue'] =
      newValue?.provider && newValue?.model ? `${newValue.provider}/${newValue.model}` : ''
    form.value['provider'] = newValue?.provider
    form.value['model'] = newValue?.model
    form.value['parameters'] = cloneDeep(newValue?.parameters || {})

    // 2.如果模型列表已加载则校验当前模型是否有效
    syncModelWithOptions()
  },
  { immediate: true }
)

watch(
  () => props.dialog_round,
  (newValue) => {
    form.value['dialog_round'] = newValue
  },
  { immediate: true }
)

onMounted(async () => {
  await loadLanguageModels()
  syncModelWithOptions()
})
</script>

<template>
  <a-trigger
    v-if="props.model_config?.provider"
    :popup-translate="[0, 12]"
    position="bl"
    trigger="click"
    @hide="hideModelTrigger"
  >
    <div class="flex items-center gap-1 cursor-pointer hover:bg-gray-100 px-1.5 py-1 rounded-lg">
      <a-avatar
        :image-url="`${apiPrefix}/language-models/${form?.provider}/icon`"
        :size="16"
        shape="square"
      />
      <div class="text-gray-700 text-xs">{{ form?.model }}</div>
      <icon-down />
    </div>
    <template #content>
      <div class="bg-white px-6 py-5 shadow rounded-lg w-[460px]">
        <!-- 标题 -->
        <div class="text-gray-700 text-base font-semibold mb-3">模型设置</div>
        <!-- 模型选择 -->
        <div class="flex flex-col gap-2 mb-2">
          <div class="text-gray-700">模型</div>
          <a-select
            v-model:model-value="form.selectValue"
            :options="modelOptions"
            class="rounded-lg mb-2"
            placeholder="请选择Agent使用的大语言模型"
            size="small"
            @change="changeModel"
          >
            <template #label="{ data }">
              <div class="flex items-center gap-2">
                <a-avatar
                  :image-url="`${apiPrefix}/language-models/${data.value.split('/')[0]}/icon`"
                  :size="16"
                  shape="square"
                />
                <a-space :size="4">
                  <div class="text-xs text-gray-700">{{ data.value.split('/')[0] }}</div>
                  <div class="text-xs text-gray-500">·</div>
                  <div class="text-xs text-gray-700">{{ data.value.split('/')[1] }}</div>
                </a-space>
              </div>
            </template>
            <template #option="{ data }">
              <div class="flex items-center gap-2">
                <a-avatar
                  :image-url="`${apiPrefix}/language-models/${data.value.split('/')[0]}/icon`"
                  :size="16"
                  shape="square"
                />
                <div class="text-xs text-gray-700 py-2">{{ data.label }}</div>
              </div>
            </template>
          </a-select>
        </div>
        <!-- 参数列表 -->
        <div class="text-gray-700 mb-2">参数</div>
        <a-spin :loading="languageModelsLoading" class="w-full">
          <div
            v-for="parameter in currentModel?.parameters"
            :key="parameter.name"
            class="flex items-center gap-2 h-8 mb-4"
          >
            <!-- 字段标签 -->
            <div class="flex items-center gap-2 text-gray-500 w-[120px] flex-shrink-0">
              <div class="text-xs">{{ parameter?.label }}</div>
              <a-tooltip :content="parameter?.help">
                <icon-question-circle />
              </a-tooltip>
            </div>
            <!-- 字段输入框 -->
            <template v-if="parameter?.options?.length > 0">
              <a-select
                v-model:model-value="form.parameters[parameter.name]"
                :default-value="parameter.default"
                :options="parameter.options"
                placeholder="请选择参数值"
              />
            </template>
            <template v-else-if="parameter.type === 'boolean'">
              <a-select
                v-model:model-value="form.parameters[parameter.name]"
                :default-value="parameter.default"
                :options="[
                  { label: '是', value: true },
                  { label: '否', value: false },
                ]"
                placeholder="请选择参数值"
              />
            </template>
            <template v-else-if="['int', 'float'].includes(parameter.type)">
              <a-slider
                v-model:model-value="form.parameters[parameter.name]"
                :default-value="parameter.default"
                :max="parameter?.max"
                :min="parameter?.min"
                :step="parameter?.type === 'float' ? 0.1 : 1"
                show-input
              />
            </template>
            <template v-else-if="parameter.type === 'string'">
              <a-input
                v-model:model-value="form.parameters[parameter.name]"
                :default-value="parameter.default"
                placeholder="请输入参数值"
              />
            </template>
          </div>
        </a-spin>
        <!-- 携带上下文轮数 -->
        <div class="text-gray-700 mb-2">输入及输出设置</div>
        <div class="flex items-center gap-2 h-8">
          <!-- 字段标签 -->
          <div class="flex items-center gap-2 text-gray-500 w-[120px] flex-shrink-0">
            <div class="text-xs">携带上下文轮数</div>
            <a-tooltip content="每次向Agent提问时需要携带的最近消息对话轮数，默认为3。">
              <icon-question-circle />
            </a-tooltip>
          </div>
          <!-- 滑动输入框 -->
          <a-slider
            v-model:model-value="form.dialog_round"
            :default-value="3"
            :max="10"
            :min="0"
            :step="1"
            show-input
          />
        </div>
      </div>
    </template>
  </a-trigger>
</template>

<style scoped></style>
